"""
数据库管理模块
"""
import pymysql
from pymysql import Connection
from typing import List, Dict, Optional
import pandas as pd
import logging
from contextlib import contextmanager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseManager:
    """MySQL 数据库管理类"""
    
    def __init__(self, host: str, port: int, user: str, password: str, database: str):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.connection: Optional[Connection] = None
    
    def connect(self):
        """建立数据库连接"""
        try:
            self.connection = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            logger.info(f"成功连接到数据库 {self.database}")
        except Exception as e:
            logger.error(f"数据库连接失败: {e}")
            raise
    
    def disconnect(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            logger.info("数据库连接已关闭")
    
    @contextmanager
    def get_cursor(self):
        """获取数据库游标的上下文管理器"""
        cursor = self.connection.cursor()
        try:
            yield cursor
            self.connection.commit()
        except Exception as e:
            self.connection.rollback()
            logger.error(f"数据库操作失败: {e}")
            raise
        finally:
            cursor.close()
    
    def execute_sql_file(self, sql_file_path: str):
        """执行 SQL 文件"""
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        statements = sql_content.split(';')
        
        with self.get_cursor() as cursor:
            for statement in statements:
                statement = statement.strip()
                if statement:
                    cursor.execute(statement)
        
        logger.info(f"SQL 文件 {sql_file_path} 执行完成")
    
    def insert_dataframe(self, df: pd.DataFrame, table_name: str, if_exists: str = 'append'):
        """将 DataFrame 插入到数据库表"""
        if df.empty:
            logger.warning(f"DataFrame 为空，跳过插入表 {table_name}")
            return
        
        from sqlalchemy import create_engine
        from sqlalchemy.engine.url import URL
        
        db_url = URL.create(
            drivername='mysql+pymysql',
            username=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
            database=self.database
        )
        
        engine = create_engine(db_url)
        
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists=if_exists,
            index=False,
            chunksize=1000
        )
        
        engine.dispose()
        logger.info(f"成功插入 {len(df)} 条记录到表 {table_name}")
    
    def query_to_dataframe(self, sql: str) -> pd.DataFrame:
        """执行查询并返回 DataFrame"""
        return pd.read_sql(sql, self.connection)
    
    def execute_query(self, sql: str) -> List[Dict]:
        """执行查询并返回字典列表"""
        with self.get_cursor() as cursor:
            cursor.execute(sql)
            return cursor.fetchall()
    
    def execute_update(self, sql: str, params: tuple = None) -> int:
        """执行更新操作"""
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.rowcount


if __name__ == '__main__':
    from config.settings import DB_CONFIG
    
    db = DatabaseManager(**DB_CONFIG)
    db.connect()
    
    result = db.execute_query("SELECT COUNT(*) as count FROM daily_trans")
    print(result)
    
    db.disconnect()
