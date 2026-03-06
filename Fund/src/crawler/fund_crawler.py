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
            
            match = re.search(r'var rankData = ({.*?});', response.text, re.DOTALL)
            if match:
                data_str = match.group(1)
                data = eval(data_str)
                funds = []
                for item in data.get('datas', []):
                    parts = item.split(',')
                    funds.append({
                        'fund_code': parts[0],
                        'fund_name': parts[1],
                        'fund_type': fund_type,
                        'scale': parts[8] if len(parts) > 8 else None,
                        'establish_date': parts[14] if len(parts) > 14 else None
                    })
                logger.info(f"获取到 {len(funds)} 只基金")
                return funds
        except Exception as e:
            logger.error(f"获取基金列表失败: {e}")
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
        
        params = {
            'fundCode': fund_code,
            'pageIndex': page,
            'pageSize': page_size,
            'startDate': start_date,
            'endDate': end_date,
            'perFundType': 0
        }
        
        try:
            response = requests.get(self.base_url, params=params, headers=self.headers)
            data = response.json()
            
            if data.get('Data') and data['Data'].get('LSJZList'):
                records = []
                for item in data['Data']['LSJZList']:
                    records.append({
                        'fund_code': fund_code,
                        'nav_date': item.get('FSRQ'),
                        'unit_nav': float(item.get('DWJZ', 0)) if item.get('DWJZ') else None,
                        'accumulated_nav': float(item.get('LJJZ', 0)) if item.get('LJJZ') else None,
                        'daily_growth_rate': float(item.get('JZZZL', 0)) if item.get('JZZZL') else None,
                        'subscription_status': item.get('SGZT'),
                        'redemption_status': item.get('SHZT')
                    })
                
                df = pd.DataFrame(records)
                logger.info(f"基金 {fund_code} 获取到 {len(df)} 条净值记录")
                return df
            else:
                logger.warning(f"基金 {fund_code} 没有获取到净值数据")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"获取基金 {fund_code} 净值数据失败: {e}")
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
