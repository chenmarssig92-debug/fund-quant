"""
量化基金研究系统 - 数据爬取模块 V2
支持获取所有基金列表、历史数据爬取、增量更新
"""
import requests
import re
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class FundDataCrawlerV2:
    """基金数据爬取类 V2 - 支持全量爬取和增量更新"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'http://fund.eastmoney.com/'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
    def get_all_fund_list(self, fund_types: List[str] = None) -> List[Dict]:
        """
        获取所有基金列表
        fund_types: 基金类型列表 ['gp', 'hh', 'zq', 'zs', 'qdii', 'fof']
        """
        if fund_types is None:
            fund_types = ['gp', 'hh', 'zq', 'zs', 'qdii', 'fof']
        
        all_funds = []
        
        for fund_type in fund_types:
            logger.info(f"正在获取 {fund_type} 类型基金列表...")
            funds = self._get_fund_list_by_type(fund_type)
            all_funds.extend(funds)
            time.sleep(0.5)
        
        logger.info(f"总共获取到 {len(all_funds)} 只基金")
        return all_funds
    
    def _get_fund_list_by_type(self, fund_type: str, page_size: int = 5000) -> List[Dict]:
        """获取指定类型的基金列表"""
        url = "http://fund.eastmoney.com/data/rankhandler.aspx"
        
        all_funds = []
        page_index = 1
        
        while True:
            params = {
                'op': 'ph',
                'dt': 'kf',
                'ft': fund_type,
                'rs': '',
                'gs': '0',
                'sc': '6yzf',
                'st': 'desc',
                'sd': (datetime.now() - timedelta(days=365*5)).strftime('%Y-%m-%d'),
                'ed': datetime.now().strftime('%Y-%m-%d'),
                'qdii': '',
                'tabSubtype': ',,,,,',
                'pi': page_index,
                'pn': page_size,
                'dx': 1
            }
            
            try:
                response = self.session.get(url, params=params, timeout=30)
                response.encoding = 'utf-8'
                
                match = re.search(r'datas:\[(.*?)\],allRecords', response.text, re.DOTALL)
                if match:
                    datas_str = match.group(1)
                    items = re.findall(r'"([^"]+)"', datas_str)
                    
                    if not items:
                        break
                    
                    for item in items:
                        parts = item.split(',')
                        if len(parts) >= 15:
                            all_funds.append({
                                'fund_code': parts[0],
                                'fund_name': parts[1],
                                'fund_type': fund_type,
                                'fund_type_name': self._get_fund_type_name(fund_type),
                                'scale': parts[8] if len(parts) > 8 and parts[8] else None,
                                'establish_date': parts[14] if len(parts) > 14 and parts[14] else None
                            })
                    
                    if len(items) < page_size:
                        break
                    
                    page_index += 1
                    time.sleep(0.3)
                else:
                    break
                    
            except Exception as e:
                logger.error(f"获取基金列表失败 (类型: {fund_type}, 页: {page_index}): {e}")
                break
        
        logger.info(f"获取到 {len(all_funds)} 只 {fund_type} 类型基金")
        return all_funds
    
    def _get_fund_type_name(self, fund_type: str) -> str:
        """获取基金类型名称"""
        type_map = {
            'gp': '股票型基金',
            'hh': '混合型基金',
            'zq': '债券型基金',
            'zs': '指数型基金',
            'qdii': 'QDII基金',
            'fof': 'FOF基金'
        }
        return type_map.get(fund_type, '其他')
    
    def get_fund_nav_history(self, fund_code: str, start_date: str = None, end_date: str = None,
                             max_retries: int = 3) -> pd.DataFrame:
        """
        获取单只基金的历史净值数据
        fund_code: 基金代码
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        max_retries: 最大重试次数
        """
        if not start_date:
            start_date = (datetime.now() - timedelta(days=365*5)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        url = "http://fund.eastmoney.com/f10/F10DataApi.aspx"
        params = {
            'type': 'lsjz',
            'code': fund_code,
            'page': 1,
            'sdate': start_date,
            'edate': end_date,
            'per': 5000
        }
        
        for retry in range(max_retries):
            try:
                response = self.session.get(url, params=params, timeout=30)
                response.encoding = 'utf-8'
                
                records = []
                rows = re.findall(r'<td[^>]*>(.*?)</td>', response.text)
                
                for i in range(0, len(rows), 7):
                    if i + 6 < len(rows):
                        try:
                            nav_date = rows[i].strip()
                            unit_nav_str = rows[i+1].strip().replace(',', '')
                            accumulated_nav_str = rows[i+2].strip().replace(',', '')
                            
                            unit_nav = float(unit_nav_str) if unit_nav_str and unit_nav_str != '--' else None
                            accumulated_nav = float(accumulated_nav_str) if accumulated_nav_str and accumulated_nav_str != '--' else None
                            
                            if nav_date and unit_nav:
                                records.append({
                                    'fund_code': fund_code,
                                    'nav_date': nav_date,
                                    'unit_nav': unit_nav,
                                    'accumulated_nav': accumulated_nav,
                                    'daily_growth_rate': None,
                                    'subscription_status': None,
                                    'redemption_status': None
                                })
                        except (ValueError, IndexError) as e:
                            continue
                
                if records:
                    df = pd.DataFrame(records)
                    logger.info(f"基金 {fund_code} 获取到 {len(df)} 条净值记录")
                    return df
                else:
                    logger.warning(f"基金 {fund_code} 没有获取到净值数据")
                    return pd.DataFrame()
                    
            except Exception as e:
                logger.error(f"获取基金 {fund_code} 净值数据失败 (重试 {retry+1}/{max_retries}): {e}")
                if retry < max_retries - 1:
                    time.sleep(1)
                else:
                    return pd.DataFrame()
        
        return pd.DataFrame()
    
    def get_fund_info(self, fund_code: str) -> Dict:
        """获取基金详细信息"""
        url = f"http://fundgz.1234567.com.cn/js/{fund_code}.js"
        try:
            response = self.session.get(url, timeout=10)
            response.encoding = 'utf-8'
            
            match = re.search(r'jsonpgz\((.*?)\)', response.text)
            if match:
                import json
                data = json.loads(match.group(1))
                return {
                    'fund_code': data.get('fundcode'),
                    'fund_name': data.get('name'),
                    'fund_type': data.get('fundtype'),
                    'establish_date': data.get('establishdate'),
                    'manager': data.get('manager'),
                    'company': data.get('fundcompany'),
                    'scale': data.get('fundscale')
                }
        except Exception as e:
            logger.error(f"获取基金 {fund_code} 详细信息失败: {e}")
        return {}
    
    def batch_crawl_nav_data(self, fund_codes: List[str], start_date: str = None, 
                             end_date: str = None, max_workers: int = 5) -> Dict[str, pd.DataFrame]:
        """
        批量爬取基金净值数据
        fund_codes: 基金代码列表
        max_workers: 并发线程数
        """
        results = {}
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_code = {
                executor.submit(self.get_fund_nav_history, code, start_date, end_date): code
                for code in fund_codes
            }
            
            for future in as_completed(future_to_code):
                code = future_to_code[future]
                try:
                    df = future.result()
                    if not df.empty:
                        results[code] = df
                except Exception as e:
                    logger.error(f"处理基金 {code} 时出错: {e}")
        
        return results


if __name__ == '__main__':
    crawler = FundDataCrawlerV2()
    
    funds = crawler.get_all_fund_list(['zq'])
    print(f"获取到 {len(funds)} 只债券基金")
    
    if funds:
        fund_code = funds[0]['fund_code']
        nav_data = crawler.get_fund_nav_history(fund_code)
        print(nav_data.head())
