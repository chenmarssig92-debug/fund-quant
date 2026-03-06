# 量化基金研究系统 V2 - 使用指南

## 🎯 系统特点

- ✅ **全量基金数据** - 支持爬取国内所有基金（股票型、混合型、债券型、指数型、QDII、FOF）
- ✅ **历史数据** - 支持爬取过去5年的历史净值数据
- ✅ **增量更新** - 智能增量更新，避免重复爬取
- ✅ **定时任务** - 每天收盘后自动更新数据
- ✅ **数据验证** - 自动验证数据完整性
- ✅ **错误处理** - 完善的错误处理和重试机制

## 📊 数据结构（参考文档）

系统采用三表结构：

1. **fund_info** - 基金基本信息表
2. **daily_trans** - 每日净值数据表
3. **result_set** - 量化分析结果表

## 🚀 快速开始

### 1. 首次部署（完整流程）

```bash
# 进入项目目录
cd ~/projects/fund-quant

# 添加执行权限
chmod +x scripts/*.sh

# 执行首次部署脚本
./scripts/initial_setup.sh
```

**首次部署会执行：**
1. 初始化数据库表结构
2. 爬取所有基金基本信息（约 10000+ 只基金）
3. 爬取历史数据（过去5年）
4. 计算量化指标
5. 导出结果到 Excel

**预计时间：** 2-4 小时（取决于网络速度和基金数量）

### 2. 日常使用

#### 方式一：手动更新

```bash
# 每日更新（增量更新最近5天数据）
python -m src.main_v2 daily-update

# 或分步执行
python -m src.main_v2 crawl-nav --days 5  # 爬取最近5天数据
python -m src.main_v2 calc                 # 计算指标
python -m src.main_v2 export               # 导出结果
```

#### 方式二：自动更新（推荐）

```bash
# 设置定时任务
crontab -e

# 添加以下内容（每天下午 16:00 自动更新）
0 16 * * * /home/mars_chen/projects/fund-quant/scripts/daily_update.sh
```

## 📋 命令说明

### 主要命令

```bash
python -m src.main_v2 [command] [options]
```

| 命令 | 说明 | 示例 |
|------|------|------|
| `init` | 初始化数据库 | `python -m src.main_v2 init` |
| `crawl-info` | 爬取基金基本信息 | `python -m src.main_v2 crawl-info` |
| `crawl-nav` | 增量爬取净值数据 | `python -m src.main_v2 crawl-nav --days 5` |
| `crawl-history` | 爬取历史数据 | `python -m src.main_v2 crawl-history --years 5` |
| `calc` | 计算量化指标 | `python -m src.main_v2 calc` |
| `export` | 导出结果 | `python -m src.main_v2 export` |
| `daily-update` | 每日更新任务 | `python -m src.main_v2 daily-update` |
| `all` | 执行完整流程 | `python -m src.main_v2 all` |

### 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--types` | 基金类型列表 | 所有类型 |
| `--years` | 历史数据年数 | 5 |
| `--days` | 增量更新天数 | 5 |
| `--output` | 输出文件路径 | output/fund_analysis_result.xlsx |

### 基金类型代码

- `gp` - 股票型基金
- `hh` - 混合型基金
- `zq` - 债券型基金
- `zs` - 指数型基金
- `qdii` - QDII基金
- `fof` - FOF基金

## 📈 使用示例

### 示例 1：只爬取债券基金

```bash
# 爬取债券基金基本信息
python -m src.main_v2 crawl-info --types zq

# 爬取债券基金历史数据
python -m src.main_v2 crawl-history --years 5

# 计算指标并导出
python -m src.main_v2 calc
python -m src.main_v2 export
```

### 示例 2：爬取多种类型基金

```bash
# 爬取股票型和混合型基金
python -m src.main_v2 crawl-info --types gp hh

# 爬取历史数据
python -m src.main_v2 crawl-history --years 3

# 计算并导出
python -m src.main_v2 calc
python -m src.main_v2 export
```

### 示例 3：增量更新

```bash
# 只更新最近3天的数据
python -m src.main_v2 crawl-nav --days 3
python -m src.main_v2 calc
python -m src.main_v2 export
```

## 🔧 高级功能

### 1. 并发爬取

修改 `src/config/settings.py`：

```python
CRAWLER_CONFIG = {
    'request_delay': 0.3,  # 请求间隔（秒）
    'max_retry': 3,        # 最大重试次数
    'timeout': 30,         # 超时时间
    'max_workers': 10      # 并发线程数
}
```

### 2. 自定义计算逻辑

修改 `sql/calculate_indicators.sql` 文件，添加自定义的量化指标计算逻辑。

### 3. 数据验证

系统会自动验证：
- 净值数据是否连续
- 是否有异常值
- 数据完整性

### 4. 错误处理

- 自动重试失败的请求（最多3次）
- 记录错误日志到 `logs/` 目录
- 失败的基金不会影响其他基金的处理

## 📊 数据查询

### 查看基金数量

```bash
mysql -u fund_user -p -e "USE fund_quant; 
SELECT fund_type, COUNT(*) as count 
FROM fund_info 
GROUP BY fund_type;"
```

### 查看净值数据量

```bash
mysql -u fund_user -p -e "USE fund_quant; 
SELECT COUNT(*) as total_records FROM daily_trans;
SELECT COUNT(DISTINCT fund_code) as fund_count FROM daily_trans;"
```

### 查看最新数据

```bash
mysql -u fund_user -p -e "USE fund_quant; 
SELECT fund_code, nav_date, unit_nav, accumulated_nav 
FROM daily_trans 
ORDER BY nav_date DESC 
LIMIT 10;"
```

### 查看分析结果

```bash
mysql -u fund_user -p -e "USE fund_quant; 
SELECT fund_code, fund_name, return_1y, max_drawdown, sharpe_ratio, score_total 
FROM result_set 
ORDER BY score_total DESC 
LIMIT 20;"
```

## 📁 文件结构

```
fund-quant/
├── src/
│   ├── crawler/
│   │   ├── fund_crawler.py      # 旧版爬虫
│   │   └── fund_crawler_v2.py   # 新版爬虫（推荐）
│   ├── database/
│   │   └── db_manager.py
│   ├── config/
│   │   └── settings.py
│   ├── main.py                   # 旧版主程序
│   └── main_v2.py                # 新版主程序（推荐）
├── sql/
│   ├── schema.sql                # 旧版表结构
│   ├── schema_v2.sql             # 新版表结构（推荐）
│   └── calculate_indicators.sql
├── scripts/
│   ├── daily_update.sh           # 每日更新脚本
│   └── initial_setup.sh          # 首次部署脚本
├── docs/
│   └── CRON_SETUP.md             # 定时任务设置指南
├── data/                         # 数据目录
├── output/                       # 输出目录
└── logs/                         # 日志目录
```

## 🐛 常见问题

### 1. 爬取速度慢

**原因：** 为了避免被封IP，设置了请求间隔

**解决：** 
- 修改 `REQUEST_DELAY` 参数（不建议低于0.3秒）
- 使用代理IP

### 2. 部分基金数据获取失败

**原因：** 
- 基金已清盘或暂停
- 网络问题
- API限制

**解决：**
- 系统会自动重试
- 查看日志文件了解详情
- 可以手动重新爬取失败的基金

### 3. 数据库连接失败

**解决：**
```bash
# 检查 MySQL 是否运行
sudo service mysql status

# 启动 MySQL
sudo service mysql start

# 检查配置
cat .env
```

### 4. 定时任务不执行

**解决：**
```bash
# 检查脚本权限
ls -l scripts/*.sh

# 添加执行权限
chmod +x scripts/*.sh

# 检查 crontab
crontab -l

# 查看 cron 日志
grep CRON /var/log/syslog
```

## 📞 技术支持

- 查看日志：`tail -f logs/fund_quant_v2.log`
- 查看错误：`grep ERROR logs/fund_quant_v2.log`
- 数据库文档：参考 `sql/schema_v2.sql`
- 定时任务：参考 `docs/CRON_SETUP.md`

## 🎉 开始使用

```bash
# 1. 首次部署
cd ~/projects/fund-quant
./scripts/initial_setup.sh

# 2. 设置定时任务
crontab -e
# 添加: 0 16 * * * /home/mars_chen/projects/fund-quant/scripts/daily_update.sh

# 3. 查看结果
ls -lh output/fund_analysis_result.xlsx
```

祝你使用愉快！🚀
