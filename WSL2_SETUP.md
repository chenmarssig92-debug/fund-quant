# WSL2 Ubuntu 环境配置指南

## 一、WSL2 环境准备

### 1. 确认 WSL2 版本

```bash
# 在 Windows PowerShell 中检查
wsl --list --verbose

# 应该显示 Ubuntu 且 VERSION 为 2
# 如果是 1，可以升级：
wsl --set-version Ubuntu 2
```

### 2. 进入 WSL2 Ubuntu

```bash
# 在 Windows 中打开 Ubuntu
# 方式1: 在开始菜单搜索 "Ubuntu"
# 方式2: 在 PowerShell 中输入
wsl

# 或直接指定 Ubuntu
wsl -d Ubuntu
```

### 3. 更新 Ubuntu 系统

```bash
# 更新软件源
sudo apt update && sudo apt upgrade -y

# 安装必要工具
sudo apt install -y build-essential curl wget git
```

## 二、安装开发环境

### 1. 安装 Python 3

```bash
# Ubuntu 20.04/22.04 通常已预装 Python 3
python3 --version

# 如果没有安装
sudo apt install -y python3 python3-pip python3-venv

# 安装 Python 开发包（编译依赖需要）
sudo apt install -y python3-dev
```

### 2. 安装 MySQL

```bash
# 安装 MySQL Server
sudo apt install -y mysql-server

# 启动 MySQL 服务
sudo service mysql start

# 检查 MySQL 状态
sudo service mysql status

# 安全配置
sudo mysql_secure_installation
```

**MySQL 配置要点：**
- 设置 root 密码（记住这个密码）
- 移除匿名用户：Yes
- 禁止远程 root 登录：Yes
- 移除测试数据库：Yes

### 3. 安装 Git

```bash
# 安装 Git
sudo apt install -y git

# 配置 Git 用户信息
git config --global user.name "你的用户名"
git config --global user.email "你的邮箱@example.com"

# 验证配置
git config --list
```

### 4. （可选）安装 Docker

```bash
# 安装 Docker 依赖
sudo apt install -y apt-transport-https ca-certificates gnupg lsb-release

# 添加 Docker 官方 GPG 密钥
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# 添加 Docker 软件源
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 安装 Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io

# 启动 Docker 服务
sudo service docker start

# 将当前用户加入 docker 组（避免每次使用 sudo）
sudo usermod -aG docker $USER

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 验证安装
docker --version
docker-compose --version
```

## 三、项目配置

### 1. 获取项目代码

**方式一：从 Windows 目录访问（推荐）**

```bash
# WSL2 可以直接访问 Windows 文件系统
# Windows 的 D:\Trae\Fund 在 WSL2 中是 /mnt/d/Trae/Fund

cd /mnt/d/Trae/Fund

# 查看文件
ls -la
```

**方式二：复制到 WSL2 文件系统（性能更好）**

```bash
# 创建项目目录
mkdir -p ~/projects
cd ~/projects

# 如果已有 Git 仓库，克隆
git clone https://github.com/你的用户名/fund-quant.git

# 或从 Windows 复制
cp -r /mnt/d/Trae/Fund ~/projects/fund-quant
cd ~/projects/fund-quant
```

**性能提示：**
- WSL2 访问 Windows 文件系统（/mnt/）性能较慢
- 建议将项目放在 WSL2 文件系统（~/）中，性能更好
- 特别是数据库和大量文件操作时

### 2. 创建 Python 虚拟环境

```bash
# 进入项目目录
cd ~/projects/fund-quant  # 或 /mnt/d/Trae/Fund

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 升级 pip
pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt
```

### 3. 配置数据库

```bash
# 登录 MySQL
sudo mysql

# 在 MySQL 命令行中执行：
CREATE DATABASE fund_quant DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER 'fund_user'@'localhost' IDENTIFIED BY 'your_strong_password';

GRANT ALL PRIVILEGES ON fund_quant.* TO 'fund_user'@'localhost';

FLUSH PRIVILEGES;

EXIT;
```

### 4. 配置环境变量

```bash
# 复制配置模板
cp .env.example .env

# 编辑配置文件
nano .env
```

**修改 .env 文件内容：**
```bash
# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=fund_user
DB_PASSWORD=your_strong_password  # 改成你的密码
DB_NAME=fund_quant

# 爬虫配置
REQUEST_DELAY=0.5
MAX_RETRY=3
TIMEOUT=30
```

**保存退出：**
- 按 `Ctrl + O` 保存
- 按 `Ctrl + X` 退出

### 5. 初始化数据库

```bash
# 确保虚拟环境已激活
source venv/bin/activate

# 初始化数据库表结构
python -m src.main init

# 测试爬取少量数据
python -m src.main crawl --type zq --limit 5

# 计算指标
python -m src.main calc

# 导出结果
python -m src.main export
```

## 四、GitHub 同步

### 1. 配置 SSH 密钥（推荐）

```bash
# 生成 SSH 密钥
ssh-keygen -t ed25519 -C "你的邮箱@example.com"

# 查看公钥
cat ~/.ssh/id_ed25519.pub

# 复制公钥内容，添加到 GitHub
# GitHub → Settings → SSH and GPG keys → New SSH key
```

### 2. 初始化 Git 仓库

```bash
# 在项目目录中
cd ~/projects/fund-quant

# 初始化 Git
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit: 量化基金研究系统"

# 添加远程仓库（使用 SSH）
git remote add origin git@github.com:你的用户名/fund-quant.git

# 推送到 GitHub
git branch -M main
git push -u origin main
```

### 3. 日常同步

```bash
# 查看状态
git status

# 添加修改
git add .

# 提交
git commit -m "更新说明"

# 推送
git push

# 拉取更新
git pull
```

## 五、定时任务配置

### 1. 设置 crontab 定时任务

```bash
# 编辑 crontab
crontab -e

# 添加以下内容（每天凌晨 2 点更新数据）
0 2 * * * cd ~/projects/fund-quant && ~/projects/fund-quant/venv/bin/python -m src.main all >> ~/projects/fund-quant/logs/cron.log 2>&1

# 查看定时任务
crontab -l
```

### 2. 确保 MySQL 自动启动

```bash
# 编辑 bashrc
nano ~/.bashrc

# 在文件末尾添加：
# 启动 MySQL 服务
sudo service mysql start

# 保存后重新加载
source ~/.bashrc
```

## 六、性能优化建议

### 1. 将项目放在 WSL2 文件系统

```bash
# 性能对比：
# Windows 文件系统 (/mnt/d/): 较慢
# WSL2 文件系统 (~/): 快 2-5 倍

# 推荐目录结构：
~/projects/fund-quant/
```

### 2. MySQL 配置优化

```bash
# 编辑 MySQL 配置
sudo nano /etc/mysql/mysql.conf.d/mysqld.cnf

# 添加或修改以下配置：
[mysqld]
innodb_buffer_pool_size = 2G
max_connections = 200
innodb_flush_log_at_trx_commit = 2
innodb_flush_method = O_DIRECT

# 重启 MySQL
sudo service mysql restart
```

### 3. Python 性能优化

```bash
# 安装更快的依赖版本
pip install --upgrade pymysql pandas numpy
```

## 七、常用命令速查

```bash
# 启动 MySQL
sudo service mysql start

# 启动 Docker（如果使用）
sudo service docker start

# 进入项目目录
cd ~/projects/fund-quant

# 激活虚拟环境
source venv/bin/activate

# 运行命令
python -m src.main all --type zq

# 查看日志
tail -f logs/fund_quant.log

# 查看定时任务日志
tail -f logs/cron.log
```

## 八、WSL2 特定技巧

### 1. 从 Windows 访问 WSL2 文件

```powershell
# 在 Windows 资源管理器中访问
# 地址栏输入：
\\wsl$\Ubuntu\home\你的用户名\projects\fund-quant
```

### 2. 从 WSL2 访问 Windows 程序

```bash
# 在 WSL2 中可以直接运行 Windows 程序
explorer.exe .  # 打开当前目录的 Windows 资源管理器
code .          # 用 VS Code 打开当前目录
```

### 3. VS Code 集成开发

```bash
# 在 WSL2 项目目录中
code .

# 会自动安装 VS Code 的 WSL 扩展
# 实现完美的 Windows + WSL2 开发体验
```

## 九、故障排查

### 1. MySQL 无法启动

```bash
# 检查错误日志
sudo tail -f /var/log/mysql/error.log

# 修复权限
sudo chown -R mysql:mysql /var/lib/mysql
sudo chmod -R 755 /var/lib/mysql

# 重新启动
sudo service mysql restart
```

### 2. Python 依赖安装失败

```bash
# 安装编译依赖
sudo apt install -y python3-dev default-libmysqlclient-dev build-essential

# 重新安装依赖
pip install -r requirements.txt
```

### 3. Git 推送失败

```bash
# 使用 SSH 而不是 HTTPS
git remote remove origin
git remote add origin git@github.com:你的用户名/fund-quant.git

# 测试 SSH 连接
ssh -T git@github.com
```

## 十、推荐工作流程

1. **开发环境**：WSL2 Ubuntu + VS Code (WSL 扩展)
2. **数据库**：WSL2 中的 MySQL
3. **代码管理**：Git + GitHub
4. **定时任务**：WSL2 crontab
5. **生产部署**：Docker 或传统服务器部署

这样既能享受 Windows 的图形界面便利，又能获得 Linux 的强大开发能力！
