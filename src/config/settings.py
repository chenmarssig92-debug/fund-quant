"""
配置文件
"""
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent.parent

load_dotenv(PROJECT_ROOT / '.env')

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'fund_quant')
}

CRAWLER_CONFIG = {
    'request_delay': float(os.getenv('REQUEST_DELAY', 0.5)),
    'max_retry': int(os.getenv('MAX_RETRY', 3)),
    'timeout': int(os.getenv('TIMEOUT', 30))
}

PATHS = {
    'data_dir': PROJECT_ROOT / 'data',
    'sql_dir': PROJECT_ROOT / 'sql',
    'logs_dir': PROJECT_ROOT / 'logs',
    'output_dir': PROJECT_ROOT / 'output'
}

for path in PATHS.values():
    path.mkdir(parents=True, exist_ok=True)
