# 部署指南

## 一、本地开发环境搭建

### 1. 安装必要软件

#### 安装 Git

**Windows:**
1. 访问 https://git-scm.com/download/win
2. 下载并安装 Git
3. 安装完成后，在命令行验证：
   ```bash
   git --version
   ```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install git
```

**macOS:**
```bash
brew install git
```

#### 安装 Python

**Windows:**
1. 访问 https://www.python.org/downloads/
2. 下载 Python 3.10+ 版本
3. 安装时勾选 "Add Python to PATH"

**Linux:**
```bash
sudo apt install python3 python3-pip python3-venv
```

#### 安装 MySQL

**Windows:**
1. 访问 https://dev.mysql.com/downloads/mysql/
2. 下载并安装 MySQL Server
3. 记住设置的 root 密码

**Linux:**
```bash
sudo apt install mysql-server
sudo mysql_secure_installation
```

### 2. 配置项目

```bash
# 进入项目目录
cd d:\Trae\Fund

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
copy .env.example .env  # Windows
# cp .env.example .env  # Linux/Mac

# 编辑 .env 文件，填入你的数据库配置
notepad .env  # Windows
# nano .env  # Linux
```

### 3. 配置数据库

```bash
# 登录 MySQL
mysql -u root -p

# 在 MySQL 命令行中执行：
CREATE DATABASE fund_quant DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'fund_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON fund_quant.* TO 'fund_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;

# 更新 .env 文件中的数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=fund_user
DB_PASSWORD=your_password
DB_NAME=fund_quant
```

## 二、GitHub 同步配置

### 1. 在 GitHub 创建仓库

1. 登录 https://github.com
2. 点击右上角 "+" → "New repository"
3. 填写仓库信息：
   - Repository name: `fund-quant`
   - Description: `量化基金研究系统`
   - 选择 Public 或 Private
   - **不要**勾选 "Initialize this repository with a README"（因为本地已有文件）
4. 点击 "Create repository"

### 2. 配置 Git 用户信息

```bash
# 设置 Git 用户名和邮箱
git config --global user.name "你的用户名"
git config --global user.email "你的邮箱@example.com"

# 验证配置
git config --list
```

### 3. 初始化本地仓库并推送到 GitHub

```bash
# 在项目目录下执行

# 初始化 Git 仓库
git init

# 添加所有文件到暂存区
git add .

# 查看将要提交的文件
git status

# 提交到本地仓库
git commit -m "Initial commit: 量化基金研究系统"

# 添加远程仓库（替换为你的 GitHub 用户名）
git remote add origin https://github.com/你的用户名/fund-quant.git

# 推送到 GitHub
git branch -M main
git push -u origin main
```

### 4. 后续同步操作

```bash
# 查看修改
git status

# 添加修改的文件
git add .

# 提交修改
git commit -m "描述你的修改内容"

# 推送到 GitHub
git push

# 如果远程有更新，先拉取
git pull
```

## 三、服务器部署

### 方式一：传统部署

#### 1. 准备服务器

推荐配置：
- CPU: 2核+
- 内存: 4GB+
- 硬盘: 50GB+
- 系统: Ubuntu 20.04/22.04

#### 2. 连接服务器

```bash
# 使用 SSH 连接服务器
ssh root@your_server_ip
```

#### 3. 安装必要软件

```bash
# 更新系统
apt update && apt upgrade -y

# 安装 Python 和相关工具
apt install -y python3 python3-pip python3-venv git

# 安装 MySQL
apt install -y mysql-server
mysql_secure_installation

# 启动 MySQL
systemctl start mysql
systemctl enable mysql
```

#### 4. 配置数据库

```bash
# 登录 MySQL
mysql

# 执行 SQL
CREATE DATABASE fund_quant DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'fund_user'@'localhost' IDENTIFIED BY 'strong_password_here';
GRANT ALL PRIVILEGES ON fund_quant.* TO 'fund_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

#### 5. 部署项目

```bash
# 创建项目目录
mkdir -p /opt/fund-quant
cd /opt/fund-quant

# 从 GitHub 克隆代码
git clone https://github.com/你的用户名/fund-quant.git .

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
nano .env
# 填入数据库配置

# 初始化数据库
python -m src.main init

# 测试运行
python -m src.main crawl --type zq --limit 5
```

#### 6. 设置定时任务

```bash
# 编辑 crontab
crontab -e

# 添加以下内容（每天凌晨 2 点更新数据）
0 2 * * * cd /opt/fund-quant && /opt/fund-quant/venv/bin/python -m src.main all >> /opt/fund-quant/logs/cron.log 2>&1

# 查看定时任务
crontab -l
```

### 方式二：Docker 部署（推荐）

#### 1. 安装 Docker

```bash
# 安装 Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# 启动 Docker
systemctl start docker
systemctl enable docker

# 安装 Docker Compose
apt install -y docker-compose
```

#### 2. 部署项目

```bash
# 创建项目目录
mkdir -p /opt/fund-quant
cd /opt/fund-quant

# 从 GitHub 克隆代码
git clone https://github.com/你的用户名/fund-quant.git .

# 使用 Docker Compose 启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

#### 3. 更新部署

```bash
cd /opt/fund-quant

# 拉取最新代码
git pull

# 重新构建并启动
docker-compose down
docker-compose build
docker-compose up -d
```

## 四、常见问题

### 1. Git 推送失败

**问题**: `fatal: 'origin' already exists`

**解决**:
```bash
git remote remove origin
git remote add origin https://github.com/你的用户名/fund-quant.git
```

### 2. 数据库连接失败

**问题**: `Can't connect to MySQL server`

**解决**:
```bash
# 检查 MySQL 是否运行
systemctl status mysql

# 检查防火墙
ufw allow 3306

# 检查用户权限
mysql -u fund_user -p
```

### 3. Python 依赖安装失败

**问题**: 安装 pymysql 等包失败

**解决**:
```bash
# Ubuntu/Debian
apt install -y python3-dev default-libmysqlclient-dev build-essential

# 重新安装依赖
pip install -r requirements.txt
```

### 4. 爬虫被封 IP

**问题**: 请求过于频繁被封

**解决**:
```bash
# 修改 .env 文件，增加请求间隔
REQUEST_DELAY=1.0

# 或在代码中设置代理
```

## 五、安全建议

1. **修改默认密码**: 修改 MySQL root 密码和应用用户密码
2. **配置防火墙**: 只开放必要的端口（22, 80, 443）
3. **使用 HTTPS**: 配置 SSL 证书
4. **定期备份**: 设置数据库定时备份
5. **日志监控**: 定期检查日志文件

## 六、备份策略

### 数据库备份

```bash
# 创建备份脚本
nano /opt/backup.sh

#!/bin/bash
BACKUP_DIR="/opt/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

mysqldump -u fund_user -p'your_password' fund_quant > $BACKUP_DIR/fund_quant_$DATE.sql

# 保留最近 7 天的备份
find $BACKUP_DIR -name "fund_quant_*.sql" -mtime +7 -delete

# 添加执行权限
chmod +x /opt/backup.sh

# 添加到定时任务（每天凌晨 3 点备份）
crontab -e
0 3 * * * /opt/backup.sh
```

## 七、监控和维护

### 查看系统状态

```bash
# 查看磁盘使用
df -h

# 查看内存使用
free -h

# 查看 Docker 容器状态
docker ps

# 查看日志
tail -f /opt/fund-quant/logs/fund_quant.log
```

### 性能优化

```bash
# MySQL 配置优化
nano /etc/mysql/mysql.conf.d/mysqld.cnf

[mysqld]
innodb_buffer_pool_size = 2G
max_connections = 200
query_cache_size = 256M

# 重启 MySQL
systemctl restart mysql
```

## 八、联系和支持

如有问题，请：
1. 查看项目 README.md
2. 检查日志文件
3. 在 GitHub 上提交 Issue
