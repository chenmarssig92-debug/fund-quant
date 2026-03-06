#!/bin/bash

echo "===================================="
echo "量化基金研究系统 - 每日自动更新"
echo "===================================="
echo

PROJECT_DIR="/home/mars_chen/projects/fund-quant"
LOG_FILE="$PROJECT_DIR/logs/daily_update.log"

cd $PROJECT_DIR

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 开始每日更新任务" >> $LOG_FILE

source venv/bin/activate

python -m src.main_v2 daily-update >> $LOG_FILE 2>&1

if [ $? -eq 0 ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 每日更新任务完成" >> $LOG_FILE
    echo "✅ 每日更新任务完成"
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 每日更新任务失败" >> $LOG_FILE
    echo "❌ 每日更新任务失败"
fi

deactivate
