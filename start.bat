@echo off
chcp 65001 >nul
echo ====================================
echo 量化基金研究系统 - 快速启动
echo ====================================
echo.

echo [1/4] 检查虚拟环境...
if not exist "venv" (
    echo 创建虚拟环境...
    python -m venv venv
)

echo [2/4] 激活虚拟环境...
call venv\Scripts\activate.bat

echo [3/4] 安装依赖...
pip install -r requirements.txt

echo [4/4] 检查配置文件...
if not exist ".env" (
    echo.
    echo 警告: 未找到 .env 配置文件！
    echo 请复制 .env.example 为 .env 并配置数据库信息
    echo.
    copy .env.example .env
    echo 已创建 .env 文件，请编辑后重新运行
    pause
    exit /b 1
)

echo.
echo ====================================
echo 环境准备完成！
echo ====================================
echo.
echo 可用命令:
echo   python -m src.main init       - 初始化数据库
echo   python -m src.main crawl      - 爬取数据
echo   python -m src.main calc       - 计算指标
echo   python -m src.main export     - 导出结果
echo   python -m src.main all        - 执行全部
echo.
echo 示例:
echo   python -m src.main crawl --type zq --limit 10
echo   python -m src.main all --type zq
echo.

set /p choice="请输入命令 (输入 'exit' 退出): "
if "%choice%"=="exit" (
    deactivate
    exit /b 0
)

%choice%
pause
