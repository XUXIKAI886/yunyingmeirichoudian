#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
运营每日抽点店铺统计系统 - 重构版主入口文件

这是重构后的主入口文件，采用清晰的模块化架构。

使用方法:
    python main.py

作者: xuxikai886
邮箱: xuxikai886@gmail.com  
版本: v2.0.0
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox

# 添加源代码目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def check_dependencies():
    """检查依赖包是否安装"""
    required_packages = [
        ('pandas', 'pandas'),
        ('matplotlib', 'matplotlib'), 
        ('openpyxl', 'openpyxl'),
        ('xlrd', 'xlrd')
    ]
    
    missing_packages = []
    
    for package_name, import_name in required_packages:
        try:
            __import__(import_name)
        except ImportError:
            missing_packages.append(package_name)
    
    if missing_packages:
        error_msg = f"""
❌ 缺少必要的Python包

请先安装以下依赖包:
{chr(10).join(f'pip install {pkg}' for pkg in missing_packages)}

或者一次性安装所有依赖:
pip install -r requirements.txt

安装完成后重新运行此程序。
        """
        # 尝试显示图形化错误消息
        try:
            root = tk.Tk()
            root.withdraw()  # 隐藏主窗口
            messagebox.showerror("缺少依赖包", error_msg)
            root.destroy()
        except:
            # 如果图形界面不可用，使用命令行输出
            print("错误：" + error_msg)
        
        return False
    
    return True

def setup_matplotlib():
    """设置matplotlib"""
    try:
        import matplotlib
        matplotlib.use('Agg')  # 使用非交互式后端
        
        import matplotlib.pyplot as plt
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS']
        plt.rcParams['axes.unicode_minus'] = False
        
        print("✅ matplotlib配置成功")
        return True
    except Exception as e:
        print(f"⚠️  matplotlib配置失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 启动运营每日抽点店铺统计系统 - 重构版 v2.0")
    print("=" * 60)
    
    # 检查依赖
    print("🔍 检查依赖包...")
    if not check_dependencies():
        input("按回车键退出...")
        sys.exit(1)
    
    print("✅ 所有依赖包检查通过")
    
    # 设置matplotlib
    print("🎨 配置图表组件...")
    setup_matplotlib()
    
    try:
        print("🖥️  启动图形界面...")
        
        # 导入GUI组件
        from gui.main_window import MainWindow
        
        # 创建主窗口
        root = tk.Tk()
        
        # 设置窗口图标（如果有的话）
        try:
            # 可以在这里设置窗口图标
            pass
        except:
            pass
        
        # 设置主题样式
        try:
            from tkinter import ttk
            style = ttk.Style()
            # 尝试使用现代主题
            available_themes = style.theme_names()
            if 'clam' in available_themes:
                style.theme_use('clam')
            elif 'vista' in available_themes:
                style.theme_use('vista')
            
            print(f"✅ GUI主题设置成功: {style.theme_use()}")
        except Exception as e:
            print(f"⚠️  GUI主题设置失败: {e}")
        
        # 创建应用实例
        app = MainWindow(root)
        
        print("✅ 图形界面启动成功！")
        print("=" * 60)
        print("📱 应用程序已就绪，请在GUI界面中操作")
        
        # 运行主循环
        root.mainloop()
        
        print("👋 应用程序已关闭")
        
    except ImportError as e:
        error_msg = f"""
❌ 无法导入GUI模块: {e}

请确保以下文件在正确位置:
- src/gui/main_window.py
- src/gui/file_selector.py
- src/gui/progress_widget.py
- src/gui/results_viewer.py
- src/core/*.py

建议重新下载完整的项目文件。
        """
        print(error_msg)
        
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("导入错误", error_msg)
            root.destroy()
        except:
            pass
            
        input("按回车键退出...")
        sys.exit(1)
        
    except Exception as e:
        error_msg = f"""
❌ 程序运行时发生错误: {e}

这可能是由于以下原因导致的:
1. 缺少必要的系统组件
2. 权限不足
3. 文件损坏
4. 系统兼容性问题

请尝试:
1. 重新安装Python依赖包
2. 以管理员身份运行
3. 检查防火墙和杀毒软件设置
        """
        print(error_msg)
        
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("运行错误", error_msg)
            root.destroy()
        except:
            pass
            
        input("按回车键退出...")
        sys.exit(1)

if __name__ == "__main__":
    # 设置控制台编码（Windows）
    try:
        if sys.platform.startswith('win'):
            import locale
            locale.setlocale(locale.LC_ALL, 'Chinese')
    except:
        pass
    
    main()
