"""
主GUI窗口模块

重构后的主窗口，将原来的超大GUI文件拆分为多个专职组件。
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import os
from typing import Optional
from gui.file_selector import FileSelector
from gui.progress_widget import ProgressWidget  
from gui.results_viewer import ResultsViewer
from core.report_generator import ReportGenerator


class MainWindow:
    """主GUI窗口类"""
    
    def __init__(self, root: tk.Tk):
        """
        初始化主窗口
        
        Args:
            root: tkinter根窗口
        """
        self.root = root
        self.root.title("运营每日抽点店铺统计系统 - 重构版 v2.0")
        self.root.geometry("900x750")
        self.root.configure(bg='#f0f0f0')
        
        # 设置窗口最小尺寸
        self.root.minsize(800, 600)
        
        # 初始化子组件
        self.file_selector = None
        self.progress_widget = None
        self.results_viewer = None
        
        # 分析结果
        self.analysis_results = None
        
        self.create_widgets()
        self.setup_layout()
        
    def create_widgets(self):
        """创建GUI组件"""
        # 主标题
        title_frame = ttk.Frame(self.root)
        title_frame.pack(pady=10, fill='x')
        
        title_label = ttk.Label(
            title_frame, 
            text="运营每日抽点店铺统计系统 - 重构版",
            font=('Arial', 16, 'bold')
        )
        title_label.pack()
        
        # 版本信息
        version_label = ttk.Label(
            title_frame,
            text="v2.0 - 模块化重构版本",
            font=('Arial', 10),
            foreground='gray'
        )
        version_label.pack()
        
        # 创建主容器
        main_frame = ttk.Frame(self.root)
        main_frame.pack(padx=20, pady=10, fill='both', expand=True)
        
        # 创建子组件
        self.file_selector = FileSelector(main_frame)
        self.progress_widget = ProgressWidget(main_frame)
        self.results_viewer = ResultsViewer(main_frame)
        
        # 创建控制按钮
        self.create_control_buttons(main_frame)
        
    def create_control_buttons(self, parent):
        """创建控制按钮"""
        control_frame = ttk.Frame(parent)
        control_frame.pack(fill='x', pady=(10, 10))
        
        # 运行按钮
        self.run_button = ttk.Button(
            control_frame, 
            text="🚀 开始分析", 
            command=self.run_analysis,
            style='Accent.TButton'
        )
        self.run_button.pack(side='left', padx=(0, 10))
        
        # 清除按钮
        clear_button = ttk.Button(
            control_frame,
            text="🗑️ 清除结果", 
            command=self.clear_results
        )
        clear_button.pack(side='left', padx=(0, 10))
        
        # 打开输出目录按钮
        self.open_output_button = ttk.Button(
            control_frame,
            text="📁 打开输出目录",
            command=self.open_output_directory,
            state='disabled'
        )
        self.open_output_button.pack(side='left')
        
        # 右侧信息按钮
        info_frame = ttk.Frame(control_frame)
        info_frame.pack(side='right')
        
        help_button = ttk.Button(
            info_frame,
            text="❓ 帮助",
            command=self.show_help
        )
        help_button.pack(side='right', padx=(10, 0))
        
        about_button = ttk.Button(
            info_frame,
            text="ℹ️ 关于",
            command=self.show_about
        )
        about_button.pack(side='right', padx=(10, 0))
    
    def setup_layout(self):
        """设置布局"""
        # 文件选择区域
        self.file_selector.pack(fill='x', pady=(0, 10))
        
        # 进度显示区域  
        self.progress_widget.pack(fill='x', pady=(0, 10))
        
        # 结果显示区域
        self.results_viewer.pack(fill='both', expand=True)
    
    def run_analysis(self):
        """运行分析"""
        # 验证输入
        if not self.validate_inputs():
            return
        
        # 禁用运行按钮
        self.run_button.config(state='disabled')
        self.open_output_button.config(state='disabled')
        
        # 清除之前的结果
        self.clear_results()
        
        # 在新线程中运行分析
        analysis_thread = threading.Thread(target=self._run_analysis_thread)
        analysis_thread.daemon = True
        analysis_thread.start()
    
    def _run_analysis_thread(self):
        """在线程中运行分析"""
        try:
            # 获取输入参数
            file_paths = self.file_selector.get_file_paths()
            
            # 创建报告生成器
            report_generator = ReportGenerator(
                progress_callback=self.update_progress,
                status_callback=self.update_status
            )
            
            # 运行分析
            results = report_generator.generate_complete_report(
                yang_file=file_paths['yang_file'],
                wang_file=file_paths['wang_file'],
                zhang_file=file_paths['zhang_file'],
                peng_file=file_paths['peng_file'],
                excel_file=file_paths['excel_file'],
                output_dir=file_paths['output_dir'],
                match_mode=file_paths.get('match_mode', 'name')
            )
            
            # 更新结果显示
            self.root.after(0, lambda: self.update_results(results))
            
        except Exception as e:
            error_msg = f"分析过程中发生错误: {str(e)}"
            self.root.after(0, lambda: self.show_error(error_msg))
        finally:
            # 重新启用按钮
            self.root.after(0, self.enable_buttons)
    
    def validate_inputs(self) -> bool:
        """验证输入"""
        return self.file_selector.validate_inputs()
    
    def update_progress(self, progress: int):
        """更新进度"""
        self.root.after(0, lambda: self.progress_widget.set_progress(progress))
    
    def update_status(self, message: str):
        """更新状态"""
        def update():
            self.progress_widget.set_status(message)
            self.results_viewer.add_log_message(message)
        self.root.after(0, update)
    
    def update_results(self, results):
        """更新结果显示"""
        self.analysis_results = results
        self.results_viewer.display_results(results)
        self.open_output_button.config(state='normal')
        
        # 显示完成消息
        messagebox.showinfo("完成", "数据分析完成！所有结果已保存到输出目录。")
    
    def show_error(self, error_msg: str):
        """显示错误信息"""
        self.update_status(error_msg)
        messagebox.showerror("错误", error_msg)
    
    def enable_buttons(self):
        """启用按钮"""
        self.run_button.config(state='normal')
        if self.analysis_results:
            self.open_output_button.config(state='normal')
    
    def clear_results(self):
        """清除结果"""
        self.analysis_results = None
        self.results_viewer.clear_results()
        self.progress_widget.reset()
        self.open_output_button.config(state='disabled')
    
    def open_output_directory(self):
        """打开输出目录"""
        output_dir = self.file_selector.get_output_directory()
        if os.path.exists(output_dir):
            os.startfile(output_dir)  # Windows
        else:
            messagebox.showwarning("警告", "输出目录不存在")
    
    def show_help(self):
        """显示帮助信息"""
        help_text = """
运营每日抽点店铺统计系统 - 使用帮助

1. 文件选择：
   - 选择三位运营人员的店铺列表文件(.txt)
   - 选择Excel抽点明细文件(.xlsx/.xls)
   - 选择或输入输出目录路径

2. 运行分析：
   - 点击"开始分析"按钮
   - 观察进度条和状态信息
   - 等待分析完成

3. 查看结果：
   - 在"结果"选项卡查看统计数据
   - 在"图表"选项卡查看可视化图表
   - 在"日志"选项卡查看详细处理日志
   - 点击"打开输出目录"查看生成的文件

4. 输出文件：
   - Excel统计报告
   - PNG可视化图表
   - 详细明细表

如有问题，请查看处理日志获取详细信息。
        """
        
        help_window = tk.Toplevel(self.root)
        help_window.title("使用帮助")
        help_window.geometry("600x500")
        help_window.transient(self.root)
        help_window.grab_set()
        
        text_widget = tk.Text(help_window, wrap='word', padx=10, pady=10)
        text_widget.pack(fill='both', expand=True)
        text_widget.insert('1.0', help_text)
        text_widget.config(state='disabled')
        
        close_button = ttk.Button(help_window, text="关闭", command=help_window.destroy)
        close_button.pack(pady=10)
    
    def show_about(self):
        """显示关于信息"""
        about_text = """
运营每日抽点店铺统计系统 - 重构版
版本: v2.0.0

这是一个经过完全重构的运营数据分析系统：

✨ 主要改进：
• 模块化架构设计
• 代码拆分和职责分离  
• 提高可维护性和扩展性
• 消除代码重复
• 改善用户体验

🏗️ 技术架构：
• 数据处理层：DataProcessor
• Excel处理层：ExcelHandler
• 图表生成层：ChartGenerator
• 报告生成层：ReportGenerator
• 用户界面层：GUI组件

👨‍💻 开发者：xuxikai886
📧 邮箱：xuxikai886@gmail.com
📅 重构时间：2025年9月

© 2025 运营数据分析系统重构版
        """
        
        messagebox.showinfo("关于", about_text)
