#!/bin/bash

echo "===================================="
echo "量化基金研究系统 - 首次完整部署"
echo "===================================="
echo

PROJECT_DIR="/home/mars_chen/projects/fund-quant"
LOG_FILE="$PROJECT_DIR/logs/initial_setup.log"

cd $PROJECT_DIR

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 开始首次部署" >> $LOG_FILE

source venv/bin/activate

echo "步骤 1/5: 初始化数据库..."
python -m src.main_v2 init >> $LOG_FILE 2>&1

echo "步骤 2/5: 爬取所有基金基本信息..."
python -m src.main_v2 crawl-info >> $LOG_FILE 2>&1

echo "步骤 3/5: 爬取历史数据（过去5年）..."
python -m src.main_v2 crawl-history --years 5 >> $LOG_FILE 2>&1

echo "步骤 4/5: 计算量化指标..."
python -m src.main_v2 calc >> $LOG_FILE 2>&1

echo "步骤 5/5: 导出结果..."
python -m src.main_v2 export >> $LOG_FILE 2>&1

if [ $? -eq 0 ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 首次部署完成" >> $LOG_FILE
    echo "✅ 首次部署完成！"
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 首次部署失败" >> $LOG_FILE
    echo "❌ 首次部署失败"
fi

deactivate
