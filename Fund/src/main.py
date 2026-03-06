"""
主程序入口
"""
import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.crawler.fund_crawler import FundDataCrawler
from src.database.db_manager import DatabaseManager
from src.config.settings import DB_CONFIG, CRAWLER_CONFIG, PATHS
import time
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(PATHS['logs_dir'] / 'fund_quant.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def init_database():
    """初始化数据库表结构"""
    db = DatabaseManager(**DB_CONFIG)
    db.connect()
    
    sql_file = PATHS['sql_dir'] / 'schema.sql'
    if sql_file.exists():
        db.execute_sql_file(str(sql_file))
        logger.info("数据库表结构初始化完成")
    else:
        logger.warning(f"SQL 文件不存在: {sql_file}")
    
    db.disconnect()


def crawl_fund_data(fund_type: str = 'all', limit: int = None):
    """
    爬取基金数据
    fund_type: 'all', 'gp', 'hh', 'zq', 'zs', 'qdii'
    limit: 限制爬取数量，None 表示不限制
    """
    crawler = FundDataCrawler()
    db = DatabaseManager(**DB_CONFIG)
    db.connect()
    
    try:
        funds = crawler.get_fund_list(fund_type)
        
        if limit:
            funds = funds[:limit]
        
        logger.info(f"开始爬取 {len(funds)} 只基金数据")
        
        for i, fund in enumerate(funds, 1):
            fund_code = fund['fund_code']
            logger.info(f"[{i}/{len(funds)}] 正在处理基金: {fund_code} - {fund.get('fund_name', '')}")
            
            try:
                nav_df = crawler.get_fund_nav_history(fund_code)
                
                if not nav_df.empty:
                    db.insert_dataframe(nav_df, 'daily_trans')
                
                time.sleep(CRAWLER_CONFIG['request_delay'])
                
            except Exception as e:
                logger.error(f"处理基金 {fund_code} 时出错: {e}")
                continue
        
        logger.info("基金数据爬取完成")
        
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
        df = db.query_to_dataframe("SELECT * FROM result_set ORDER BY fund_code")
        
        df.to_excel(output_file, index=False, engine='openpyxl')
        logger.info(f"结果已导出到: {output_file}")
        
    finally:
        db.disconnect()


def main():
    parser = argparse.ArgumentParser(description='量化基金研究系统')
    parser.add_argument('command', choices=['init', 'crawl', 'calc', 'export', 'all'],
                       help='执行的命令: init-初始化数据库, crawl-爬取数据, calc-计算指标, export-导出结果, all-执行全部')
    parser.add_argument('--type', default='zq', help='基金类型: all/gp/hh/zq/zs/qdii')
    parser.add_argument('--limit', type=int, help='限制爬取数量')
    parser.add_argument('--output', help='输出文件路径')
    
    args = parser.parse_args()
    
    if args.command == 'init':
        init_database()
    elif args.command == 'crawl':
        crawl_fund_data(args.type, args.limit)
    elif args.command == 'calc':
        calculate_indicators()
    elif args.command == 'export':
        export_to_excel(args.output)
    elif args.command == 'all':
        init_database()
        crawl_fund_data(args.type, args.limit)
        calculate_indicators()
        export_to_excel(args.output)


if __name__ == '__main__':
    main()
