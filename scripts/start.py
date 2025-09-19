#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通用启动脚本

支持跨平台的启动脚本，适用于Windows、Linux、macOS。
"""

import os
import sys
import subprocess
import platform

def print_banner():
    """打印启动横幅"""
    print("=" * 60)
    print("  运营每日抽点店铺统计系统 - 重构版")
    print("  版本: v2.0.0")
    print("  平台:", platform.system(), platform.release())
    print("=" * 60)
    print()

def check_python_version():
    """检查Python版本"""
    print("🔍 检查Python版本...")
    
    if sys.version_info < (3, 7):
        print("❌ Python版本过低，需要Python 3.7或更高版本")
        print(f"   当前版本: {platform.python_version()}")
        return False
    
    print(f"✅ Python版本检查通过: {platform.python_version()}")
    return True

def install_dependencies():
    """安装依赖包"""
    print("📦 检查并安装依赖包...")
    
    try:
        # 获取项目根目录
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_dir = os.path.dirname(script_dir)
        requirements_file = os.path.join(project_dir, "requirements.txt")
        
        if os.path.exists(requirements_file):
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", requirements_file
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ 依赖包安装完成")
                return True
            else:
                print("⚠️  依赖包安装可能有问题，尝试继续运行...")
                print(f"   错误信息: {result.stderr}")
                return True  # 继续尝试运行
        else:
            print("⚠️  未找到requirements.txt文件，跳过依赖安装")
            return True
            
    except Exception as e:
        print(f"⚠️  依赖包安装失败: {e}")
        return True  # 继续尝试运行

def start_application():
    """启动应用程序"""
    print("🚀 启动应用程序...")
    
    try:
        # 获取项目根目录
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_dir = os.path.dirname(script_dir)
        main_file = os.path.join(project_dir, "main.py")
        
        if os.path.exists(main_file):
            # 切换到项目目录
            os.chdir(project_dir)
            
            # 启动主程序
            subprocess.run([sys.executable, main_file])
            
            print("👋 应用程序已退出")
            return True
        else:
            print("❌ 未找到main.py文件")
            return False
            
    except Exception as e:
        print(f"❌ 启动应用程序失败: {e}")
        return False

def main():
    """主函数"""
    print_banner()
    
    # 检查Python版本
    if not check_python_version():
        input("按回车键退出...")
        sys.exit(1)
    
    # 安装依赖包
    if not install_dependencies():
        input("按回车键退出...")
        sys.exit(1)
    
    print()
    
    # 启动应用程序
    if not start_application():
        input("按回车键退出...")
        sys.exit(1)

if __name__ == "__main__":
    main()
