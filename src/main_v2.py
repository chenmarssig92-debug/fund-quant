"""
主程序入口 V2
支持全量爬取、增量更新、定时任务
"""
import sys
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import List

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.crawler.fund_crawler_v2 import FundDataCrawlerV2
from src.database.db_manager import DatabaseManager
from src.config.settings import DB_CONFIG, CRAWLER_CONFIG, PATHS
import time
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(PATHS['logs_dir'] / 'fund_quant_v2.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def init_database_v2():
    """初始化数据库表结构 V2"""
    db = DatabaseManager(**DB_CONFIG)
    db.connect()
    
    sql_file = PATHS['sql_dir'] / 'schema_v2.sql'
    if sql_file.exists():
        db.execute_sql_file(str(sql_file))
        logger.info("数据库表结构初始化完成 V2")
    else:
        logger.warning(f"SQL 文件不存在: {sql_file}")
    
    db.disconnect()


def crawl_all_fund_info(fund_types: List[str] = None):
    """
    爬取所有基金基本信息
    fund_types: 基金类型列表，None 表示所有类型
    """
    crawler = FundDataCrawlerV2()
    db = DatabaseManager(**DB_CONFIG)
    db.connect()
    
    try:
        logger.info("开始爬取所有基金基本信息...")
        funds = crawler.get_all_fund_list(fund_types)
        
        if funds:
            df = pd.DataFrame(funds)
            
            from sqlalchemy import create_engine
            from sqlalchemy.engine.url import URL
            
            db_url = URL.create(
                drivername='mysql+pymysql',
                username=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                host=DB_CONFIG['host'],
                port=DB_CONFIG['port'],
                database=DB_CONFIG['database']
            )
            
            engine = create_engine(db_url)
            
            df.to_sql(
                name='fund_info',
                con=engine,
                if_exists='replace',
                index=False,
                chunksize=1000
            )
            
            engine.dispose()
            logger.info(f"成功保存 {len(funds)} 只基金基本信息")
        
    finally:
        db.disconnect()


def crawl_nav_data_incremental(fund_codes: List[str] = None, days: int = 5):
    """
    增量爬取净值数据（最近N天）
    fund_codes: 基金代码列表，None 表示所有基金
    days: 爬取最近几天的数据
    """
    crawler = FundDataCrawlerV2()
    db = DatabaseManager(**DB_CONFIG)
    db.connect()
    
    try:
        if fund_codes is None:
            result = db.execute_query("SELECT fund_code FROM fund_info WHERE status = 'active'")
            fund_codes = [r['fund_code'] for r in result]
        
        logger.info(f"开始增量爬取 {len(fund_codes)} 只基金的净值数据（最近 {days} 天）")
        
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        end_date = datetime.now().strftime('%Y-%m-%d')
        
        success_count = 0
        fail_count = 0
        
        for i, fund_code in enumerate(fund_codes, 1):
            try:
                logger.info(f"[{i}/{len(fund_codes)}] 正在处理基金: {fund_code}")
                
                last_date_result = db.execute_query(
                    f"SELECT MAX(nav_date) as max_date FROM daily_trans WHERE fund_code = '{fund_code}'"
                )
                last_date = last_date_result[0]['max_date'] if last_date_result else None
                
                if last_date:
                    crawl_start = (last_date + timedelta(days=1)).strftime('%Y-%m-%d')
                else:
                    crawl_start = start_date
                
                nav_df = crawler.get_fund_nav_history(fund_code, crawl_start, end_date)
                
                if not nav_df.empty:
                    db.insert_dataframe(nav_df, 'daily_trans')
                    success_count += 1
                else:
                    fail_count += 1
                
                time.sleep(CRAWLER_CONFIG['request_delay'])
                
            except Exception as e:
                logger.error(f"处理基金 {fund_code} 时出错: {e}")
                fail_count += 1
                continue
        
        logger.info(f"净值数据爬取完成: 成功 {success_count}, 失败 {fail_count}")
        
    finally:
        db.disconnect()


def crawl_historical_data(fund_codes: List[str] = None, years: int = 5):
    """
    爬取历史数据（过去N年）
    fund_codes: 基金代码列表，None 表示所有基金
    years: 爬取过去几年的数据
    """
    crawler = FundDataCrawlerV2()
    db = DatabaseManager(**DB_CONFIG)
    db.connect()
    
    try:
        if fund_codes is None:
            result = db.execute_query("SELECT fund_code FROM fund_info WHERE status = 'active'")
            fund_codes = [r['fund_code'] for r in result]
        
        logger.info(f"开始爬取 {len(fund_codes)} 只基金的历史数据（过去 {years} 年）")
        
        start_date = (datetime.now() - timedelta(days=365*years)).strftime('%Y-%m-%d')
        end_date = datetime.now().strftime('%Y-%m-%d')
        
        success_count = 0
        fail_count = 0
        
        for i, fund_code in enumerate(fund_codes, 1):
            try:
                logger.info(f"[{i}/{len(fund_codes)}] 正在处理基金: {fund_code}")
                
                nav_df = crawler.get_fund_nav_history(fund_code, start_date, end_date)
                
                if not nav_df.empty:
                    db.insert_dataframe(nav_df, 'daily_trans')
                    success_count += 1
                else:
                    fail_count += 1
                
                time.sleep(CRAWLER_CONFIG['request_delay'])
                
            except Exception as e:
                logger.error(f"处理基金 {fund_code} 时出错: {e}")
                fail_count += 1
                continue
        
        logger.info(f"历史数据爬取完成: 成功 {success_count}, 失败 {fail_count}")
        
    finally:
        db.disconnect()


def calculate_indicators():
    """计算量化指标"""
    db = DatabaseManager(**DB_CONFIG)
    db.connect()
    
    try:
        sql_file = PATHS['sql_dir'] / 'calculate_indicators.sql'
        if sql_file.exists():
            db.execute_sql_file(str(sql_file))
            logger.info("量化指标计算完成")
        else:
            logger.warning(f"SQL 文件不存在: {sql_file}")
    finally:
        db.disconnect()


def export_to_excel(output_file: str = None):
    """导出结果到 Excel"""
    import pandas as pd
    
    if not output_file:
        output_file = PATHS['output_dir'] / 'fund_analysis_result.xlsx'
    
    db = DatabaseManager(**DB_CONFIG)
    db.connect()
    
    try:
        df = db.query_to_dataframe("SELECT * FROM result_set ORDER BY score_total DESC")
        
        df.to_excel(output_file, index=False, engine='openpyxl')
        logger.info(f"结果已导出到: {output_file}")
        
    finally:
        db.disconnect()


def daily_update():
    """每日更新任务"""
    logger.info("=" * 60)
    logger.info("开始每日更新任务")
    logger.info("=" * 60)
    
    try:
        crawl_nav_data_incremental(days=5)
        calculate_indicators()
        export_to_excel()
        
        logger.info("每日更新任务完成")
        
    except Exception as e:
        logger.error(f"每日更新任务失败: {e}")
        import traceback
        traceback.print_exc()


def main():
    parser = argparse.ArgumentParser(description='量化基金研究系统 V2')
    parser.add_argument('command', 
                       choices=['init', 'crawl-info', 'crawl-nav', 'crawl-history', 
                               'calc', 'export', 'daily-update', 'all'],
                       help='执行的命令')
    parser.add_argument('--types', nargs='+', help='基金类型: gp/hh/zq/zs/qdii/fof')
    parser.add_argument('--years', type=int, default=5, help='历史数据年数')
    parser.add_argument('--days', type=int, default=5, help='增量更新天数')
    parser.add_argument('--output', help='输出文件路径')
    
    args = parser.parse_args()
    
    if args.command == 'init':
        init_database_v2()
    elif args.command == 'crawl-info':
        crawl_all_fund_info(args.types)
    elif args.command == 'crawl-nav':
        crawl_nav_data_incremental(days=args.days)
    elif args.command == 'crawl-history':
        crawl_historical_data(years=args.years)
    elif args.command == 'calc':
        calculate_indicators()
    elif args.command == 'export':
        export_to_excel(args.output)
    elif args.command == 'daily-update':
        daily_update()
    elif args.command == 'all':
        init_database_v2()
        crawl_all_fund_info(args.types)
        crawl_historical_data(years=args.years)
        calculate_indicators()
        export_to_excel(args.output)


if __name__ == '__main__':
    import pandas as pd
    main()
