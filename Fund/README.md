# 量化基金研究系统

基于 Python + MySQL 的量化基金数据爬取、分析和筛选系统。

## 项目结构

```
Fund/
├── src/                    # 源代码
│   ├── crawler/           # 数据爬取模块
│   │   └── fund_crawler.py
│   ├── database/          # 数据库管理模块
│   │   └── db_manager.py
│   ├── config/            # 配置文件
│   │   └── settings.py
│   └── main.py            # 主程序入口
├── sql/                   # SQL 脚本
│   ├── schema.sql         # 数据库表结构
│   └── calculate_indicators.sql  # 量化指标计算
├── data/                  # 数据目录
├── output/                # 输出目录
├── logs/                  # 日志目录
├── requirements.txt       # Python 依赖
├── .env.example          # 环境变量示例
└── .gitignore            # Git 忽略文件
```

## 快速开始

### 1. 本地开发环境

```bash
# 克隆仓库
git clone https://github.com/your-username/fund-quant.git
cd fund-quant

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 复制环境变量配置
cp .env.example .env
# 编辑 .env 文件，填入数据库配置

# 初始化数据库
python -m src.main init

# 爬取数据 (示例：爬取债券基金)
python -m src.main crawl --type zq --limit 10

# 计算指标
python -m src.main calc

# 导出结果
python -m src.main export
```

### 2. 服务器部署

#### 方式一：直接部署

```bash
# 在服务器上
git clone https://github.com/your-username/fund-quant.git
cd fund-quant

# 安装 Python 和 pip
sudo apt update
sudo apt install python3 python3-pip python3-venv mysql-server

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
nano .env  # 编辑配置

# 初始化并运行
python -m src.main all --type zq
```

#### 方式二：使用 Docker (推荐)

```bash
# 构建镜像
docker build -t fund-quant .

# 运行容器
docker run -d \
  --name fund-quant \
  -e DB_HOST=your_mysql_host \
  -e DB_PORT=3306 \
  -e DB_USER=root \
  -e DB_PASSWORD=your_password \
  -e DB_NAME=fund_quant \
  fund-quant
```

### 3. 设置定时任务

```bash
# 编辑 crontab
crontab -e

# 每天凌晨 2 点更新数据
0 2 * * * cd /path/to/fund-quant && /path/to/venv/bin/python -m src.main all >> /path/to/logs/cron.log 2>&1
```

## GitHub 同步

### 初始化 Git 仓库

```bash
# 在项目目录下
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit: 量化基金研究系统"

# 添加远程仓库
git remote add origin https://github.com/your-username/fund-quant.git

# 推送到 GitHub
git push -u origin main
```

### 日常同步

```bash
# 查看状态
git status

# 添加修改的文件
git add .

# 提交
git commit -m "描述你的修改"

# 推送到 GitHub
git push

# 在服务器上拉取最新代码
git pull
```

## 数据库配置

### MySQL 安装

```bash
# Ubuntu/Debian
sudo apt install mysql-server
sudo mysql_secure_installation

# 创建数据库用户
sudo mysql
CREATE USER 'fund_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON fund_quant.* TO 'fund_user'@'localhost';
FLUSH PRIVILEGES;
```

### 数据库表结构

系统会自动创建以下表：
- `fund_info`: 基金基本信息
- `daily_trans`: 每日净值数据
- `daily_calc`: 计算中间结果
- `result_set`: 最终分析结果

## 使用说明

### 命令参数

```bash
python -m src.main [command] [options]

命令:
  init      初始化数据库表结构
  crawl     爬取基金数据
  calc      计算量化指标
  export    导出结果到 Excel
  all       执行全部步骤

选项:
  --type    基金类型: all/gp(股票)/hh(混合)/zq(债券)/zs(指数)/qdii
  --limit   限制爬取数量
  --output  输出文件路径
```

### 示例

```bash
# 只爬取前 100 只债券基金
python -m src.main crawl --type zq --limit 100

# 导出到指定文件
python -m src.main export --output ./output/my_analysis.xlsx

# 完整流程
python -m src.main all --type zq --limit 50
```

## 注意事项

1. **数据安全**: `.env` 文件包含敏感信息，已添加到 `.gitignore`，不会被提交到 GitHub
2. **爬虫频率**: 默认请求间隔 0.5 秒，避免被封 IP
3. **数据量**: 全部基金数据量较大，建议先用 `--limit` 参数测试
4. **定期更新**: 建议设置定时任务每天更新数据

## 技术架构

```
Python (数据爬取) → MySQL (数据存储与计算) → Excel (结果呈现)
```

## License

MIT License
