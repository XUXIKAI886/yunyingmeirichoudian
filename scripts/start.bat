@echo off
chcp 65001 >nul
title 运营每日抽点店铺统计系统 - 重构版

echo ========================================
echo   运营每日抽点店铺统计系统 - 重构版
echo   版本: v2.0.0
echo ========================================
echo.

echo [INFO] 正在检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] 未找到Python环境，请先安装Python 3.7或更高版本。
    echo [INFO] 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [OK] Python环境检测通过。
echo.

echo [INFO] 正在检查并安装依赖包...
cd /d "%~dp0.."
pip install -r requirements.txt >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN] 依赖包安装可能有问题，尝试继续运行...
) else (
    echo [OK] 依赖包检查完成。
)
echo.

echo [INFO] 正在启动图形界面应用...
echo.
python main.py

echo.
echo [INFO] 应用已关闭。
pause
