#!/bin/bash

echo "===================================="
echo "量化基金研究系统 - WSL2 快速配置"
echo "===================================="
echo

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查是否在 WSL 中
if ! grep -qi microsoft /proc/version; then
    echo -e "${RED}错误: 此脚本仅适用于 WSL2 环境${NC}"
    exit 1
fi

echo -e "${YELLOW}[1/7] 更新系统...${NC}"
sudo apt update && sudo apt upgrade -y

echo -e "${YELLOW}[2/7] 安装必要工具...${NC}"
sudo apt install -y build-essential curl wget git python3 python3-pip python3-venv python3-dev

echo -e "${YELLOW}[3/7] 安装 MySQL...${NC}"
if ! command -v mysql &> /dev/null; then
    sudo apt install -y mysql-server
    echo -e "${GREEN}MySQL 安装完成${NC}"
    echo -e "${YELLOW}请运行以下命令配置 MySQL：${NC}"
    echo "  sudo service mysql start"
    echo "  sudo mysql_secure_installation"
else
    echo -e "${GREEN}MySQL 已安装${NC}"
fi

echo -e "${YELLOW}[4/7] 启动 MySQL 服务...${NC}"
sudo service mysql start

echo -e "${YELLOW}[5/7] 检查项目环境...${NC}"
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

echo -e "${YELLOW}[6/7] 激活虚拟环境并安装依赖...${NC}"
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo -e "${YELLOW}[7/7] 检查配置文件...${NC}"
if [ ! -f ".env" ]; then
    echo -e "${RED}未找到 .env 配置文件${NC}"
    cp .env.example .env
    echo -e "${GREEN}已创建 .env 文件${NC}"
    echo -e "${YELLOW}请编辑 .env 文件配置数据库信息：${NC}"
    echo "  nano .env"
    echo
    echo -e "${YELLOW}数据库配置步骤：${NC}"
    echo "  1. sudo mysql"
    echo "  2. CREATE DATABASE fund_quant DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
    echo "  3. CREATE USER 'fund_user'@'localhost' IDENTIFIED BY 'your_password';"
    echo "  4. GRANT ALL PRIVILEGES ON fund_quant.* TO 'fund_user'@'localhost';"
    echo "  5. FLUSH PRIVILEGES;"
    echo "  6. EXIT;"
    echo
    echo -e "${YELLOW}配置完成后，重新运行此脚本${NC}"
    exit 1
fi

echo
echo -e "${GREEN}===================================="
echo "环境配置完成！"
echo "====================================${NC}"
echo
echo "可用命令："
echo "  python -m src.main init       - 初始化数据库"
echo "  python -m src.main crawl      - 爬取数据"
echo "  python -m src.main calc       - 计算指标"
echo "  python -m src.main export     - 导出结果"
echo "  python -m src.main all        - 执行全部"
echo
echo "示例："
echo "  python -m src.main crawl --type zq --limit 10"
echo "  python -m src.main all --type zq"
echo

read -p "是否现在初始化数据库？(y/n): " init_db
if [ "$init_db" = "y" ] || [ "$init_db" = "Y" ]; then
    python -m src.main init
    echo -e "${GREEN}数据库初始化完成！${NC}"
    echo
    read -p "是否测试爬取 5 只债券基金数据？(y/n): " test_crawl
    if [ "$test_crawl" = "y" ] || [ "$test_crawl" = "Y" ]; then
        python -m src.main crawl --type zq --limit 5
        python -m src.main calc
        python -m src.main export
        echo -e "${GREEN}测试完成！请查看 output 目录中的结果文件${NC}"
    fi
fi
