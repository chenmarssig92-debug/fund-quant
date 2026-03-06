"""
量化基金研究系统 - 数据爬取模块
从天天基金网等网站爬取基金历史净值数据
"""
import requests
import re
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class FundDataCrawler:
    """基金数据爬取类"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'http://fund.eastmoney.com/'
        }
        self.base_url = "http://api.fund.eastmoney.com/f10/lsjz"
    
    def get_fund_list(self, fund_type: str = 'all') -> List[Dict]:
        """
        获取基金列表
        fund_type: 'all', 'gp'(股票型), 'hh'(混合型), 'zq'(债券型), 'zs'(指数型), 'qdii'(QDII)
        """
        url = "http://fund.eastmoney.com/data/rankhandler.aspx"
        params = {
            'op': 'ph',
            'dt': 'kf',
            'ft': fund_type,
            'rs': '',
            'gs': '0',
            'sc': '6yzf',
            'st': 'desc',
            'sd': (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d'),
            'ed': datetime.now().strftime('%Y-%m-%d'),
            'qdii': '',
            'tabSubtype': ',,,,,',
            'pi': 1,
            'pn': 5000,
            'dx': 1
        }
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.encoding = 'utf-8'
            
            funds = []
            
            match = re.search(r'datas:\[(.*?)\],allRecords', response.text, re.DOTALL)
            if match:
                datas_str = match.group(1)
                
                items = re.findall(r'"([^"]+)"', datas_str)
                
                for item in items:
                    parts = item.split(',')
                    if len(parts) >= 2:
                        funds.append({
                            'fund_code': parts[0],
                            'fund_name': parts[1],
                            'fund_type': fund_type,
                            'scale': parts[8] if len(parts) > 8 else None,
                            'establish_date': parts[14] if len(parts) > 14 else None
                        })
                
                logger.info(f"获取到 {len(funds)} 只基金")
                return funds
            else:
                logger.error("未找到 datas 数据")
                logger.debug(f"返回内容: {response.text[:500]}")
        except Exception as e:
            logger.error(f"获取基金列表失败: {e}")
            import traceback
            traceback.print_exc()
        return []
    
    def get_fund_nav_history(self, fund_code: str, start_date: str = None, end_date: str = None, 
                             page: int = 1, page_size: int = 5000) -> pd.DataFrame:
        """
        获取单只基金的历史净值数据
        fund_code: 基金代码
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        """
        if not start_date:
            start_date = (datetime.now() - timedelta(days=365*3)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        url = f"http://fund.eastmoney.com/f10/F10DataApi.aspx"
        params = {
            'type': 'lsjz',
            'code': fund_code,
            'page': page,
            'sdate': start_date,
            'edate': end_date,
            'per': page_size
        }
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.encoding = 'utf-8'
            
            records = []
            
            import re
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
            logger.error(f"获取基金 {fund_code} 净值数据失败: {e}")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()
    
    def get_fund_info(self, fund_code: str) -> Dict:
        """获取基金基本信息"""
        url = f"http://fundgz.1234567.com.cn/js/{fund_code}.js"
        try:
            response = requests.get(url, headers=self.headers)
            response.encoding = 'utf-8'
            
            match = re.search(r'jsonpgz\((.*?)\)', response.text)
            if match:
                data = eval(match.group(1))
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
            logger.error(f"获取基金 {fund_code} 基本信息 failed: {e}")
        return {}


if __name__ == '__main__':
    crawler = FundDataCrawler()
    
    funds = crawler.get_fund_list('zq')
    print(f"获取到 {len(funds)} 只债券基金")
    
    if funds:
        fund_code = funds[0]['fund_code']
        nav_data = crawler.get_fund_nav_history(fund_code)
        print(nav_data.head())
