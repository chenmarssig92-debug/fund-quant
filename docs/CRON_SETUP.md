# 定时任务设置指南

## 一、设置 crontab 定时任务

### 1. 编辑 crontab

```bash
crontab -e
```

### 2. 添加定时任务

在文件末尾添加以下内容：

```bash
# 每天下午 16:00 更新基金数据（收盘后半小时）
0 16 * * * /home/mars_chen/projects/fund-quant/scripts/daily_update.sh

# 每周一凌晨 2:00 重新计算所有指标
0 2 * * 1 cd /home/mars_chen/projects/fund-quant && /home/mars_chen/projects/fund-quant/venv/bin/python -m src.main_v2 calc

# 每月1号凌晨 3:00 更新基金基本信息
0 3 1 * * cd /home/mars_chen/projects/fund-quant && /home/mars_chen/projects/fund-quant/venv/bin/python -m src.main_v2 crawl-info
```

### 3. 查看定时任务

```bash
crontab -l
```

### 4. 定时任务说明

| 时间 | 任务 | 说明 |
|------|------|------|
| 每天 16:00 | daily_update.sh | 更新当日净值数据 |
| 每周一 02:00 | calc | 重新计算量化指标 |
| 每月1号 03:00 | crawl-info | 更新基金基本信息 |

## 二、使用 systemd 服务（推荐）

### 1. 创建服务文件

```bash
sudo nano /etc/systemd/system/fund-update.service
```

内容：

```ini
[Unit]
Description=Fund Quant Daily Update Service
After=network.target mysql.service

[Service]
Type=oneshot
User=mars_chen
WorkingDirectory=/home/mars_chen/projects/fund-quant
ExecStart=/home/mars_chen/projects/fund-quant/scripts/daily_update.sh
StandardOutput=append:/home/mars_chen/projects/fund-quant/logs/systemd.log
StandardError=append:/home/mars_chen/projects/fund-quant/logs/systemd_error.log

[Install]
WantedBy=multi-user.target
```

### 2. 创建定时器

```bash
sudo nano /etc/systemd/system/fund-update.timer
```

内容：

```ini
[Unit]
Description=Run fund update daily at 16:00

[Timer]
OnCalendar=*-*-* 16:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

### 3. 启用服务

```bash
# 重新加载 systemd
sudo systemctl daemon-reload

# 启用定时器
sudo systemctl enable fund-update.timer

# 启动定时器
sudo systemctl start fund-update.timer

# 查看状态
sudo systemctl status fund-update.timer

# 查看所有定时器
systemctl list-timers
```

## 三、日志管理

### 1. 查看日志

```bash
# 查看每日更新日志
tail -f /home/mars_chen/projects/fund-quant/logs/daily_update.log

# 查看系统日志
tail -f /home/mars_chen/projects/fund-quant/logs/fund_quant_v2.log

# 查看 cron 日志
grep CRON /var/log/syslog
```

### 2. 日志轮转

创建日志轮转配置：

```bash
sudo nano /etc/logrotate.d/fund-quant
```

内容：

```
/home/mars_chen/projects/fund-quant/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 0644 mars_chen mars_chen
}
```

## 四、监控和告警

### 1. 创建监控脚本

```bash
nano /home/mars_chen/projects/fund-quant/scripts/monitor.sh
```

内容：

```bash
#!/bin/bash

LOG_FILE="/home/mars_chen/projects/fund-quant/logs/daily_update.log"
ERROR_COUNT=$(grep -c "ERROR" $LOG_FILE | tail -1)

if [ $ERROR_COUNT -gt 10 ]; then
    echo "警告: 发现 $ERROR_COUNT 个错误" | mail -s "基金系统告警" your-email@example.com
fi
```

### 2. 添加监控定时任务

```bash
crontab -e
```

添加：

```bash
# 每天晚上检查错误
0 20 * * * /home/mars_chen/projects/fund-quant/scripts/monitor.sh
```

## 五、手动执行

### 1. 手动执行每日更新

```bash
cd /home/mars_chen/projects/fund-quant
source venv/bin/activate
python -m src.main_v2 daily-update
deactivate
```

### 2. 手动执行完整流程

```bash
cd /home/mars_chen/projects/fund-quant
./scripts/initial_setup.sh
```

## 六、常见问题

### 1. crontab 不执行

检查：
- 脚本是否有执行权限：`chmod +x scripts/daily_update.sh`
- 路径是否正确
- 环境变量是否设置

### 2. MySQL 未启动

在脚本开头添加：

```bash
sudo service mysql start
```

### 3. 权限问题

确保脚本有执行权限：

```bash
chmod +x /home/mars_chen/projects/fund-quant/scripts/*.sh
```

## 七、测试定时任务

### 1. 测试脚本

```bash
# 手动执行脚本测试
/home/mars_chen/projects/fund-quant/scripts/daily_update.sh
```

### 2. 测试 crontab

临时添加一个测试任务：

```bash
# 每分钟执行一次（测试用）
*/1 * * * * date >> /tmp/cron_test.log
```

查看日志：

```bash
tail -f /tmp/cron_test.log
```

测试成功后删除测试任务。
