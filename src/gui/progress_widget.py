"""
进度显示组件

专门处理进度条和状态显示的组件。
"""

import tkinter as tk
from tkinter import ttk


class ProgressWidget:
    """进度显示组件类"""
    
    def __init__(self, parent):
        """初始化进度组件"""
        self.parent = parent
        
        # 进度相关变量
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="准备就绪")
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建进度组件"""
        self.frame = ttk.LabelFrame(self.parent, text="📊 处理进度", padding=10)
        
        # 进度条
        self.progress_bar = ttk.Progressbar(
            self.frame,
            variable=self.progress_var,
            maximum=100,
            length=500
        )
        self.progress_bar.pack(fill='x', pady=(0, 10))
        
        # 进度百分比标签
        self.progress_label = ttk.Label(self.frame, text="0%")
        self.progress_label.pack(pady=(0, 5))
        
        # 状态标签
        self.status_label = ttk.Label(
            self.frame,
            textvariable=self.status_var,
            font=('Arial', 9)
        )
        self.status_label.pack()
        
        # 时间信息标签
        self.time_label = ttk.Label(
            self.frame,
            text="",
            font=('Arial', 8),
            foreground='gray'
        )
        self.time_label.pack(pady=(5, 0))
    
    def set_progress(self, progress: int):
        """设置进度"""
        self.progress_var.set(progress)
        self.progress_label.config(text=f"{progress}%")
        
        # 根据进度设置颜色
        if progress < 30:
            color = 'blue'
        elif progress < 70:
            color = 'orange'
        elif progress < 100:
            color = 'purple'
        else:
            color = 'green'
        
        # 更新进度条样式（如果支持）
        try:
            style = ttk.Style()
            style.configure("Colored.Horizontal.TProgressbar", background=color)
            self.progress_bar.config(style="Colored.Horizontal.TProgressbar")
        except:
            pass  # 忽略样式设置错误
    
    def set_status(self, message: str):
        """设置状态消息"""
        self.status_var.set(message)
        
        # 添加时间信息
        from datetime import datetime
        current_time = datetime.now().strftime("%H:%M:%S")
        self.time_label.config(text=f"更新时间: {current_time}")
    
    def reset(self):
        """重置进度"""
        self.progress_var.set(0)
        self.progress_label.config(text="0%")
        self.status_var.set("准备就绪")
        self.time_label.config(text="")
        
        # 重置进度条样式
        try:
            self.progress_bar.config(style="TProgressbar")
        except:
            pass
    
    def set_completed(self):
        """设置为完成状态"""
        self.set_progress(100)
        self.set_status("✅ 分析完成!")
    
    def set_error(self, error_msg: str = "❌ 分析失败"):
        """设置为错误状态"""
        self.set_status(error_msg)
        
        # 设置进度条为错误样式
        try:
            style = ttk.Style()
            style.configure("Error.Horizontal.TProgressbar", background='red')
            self.progress_bar.config(style="Error.Horizontal.TProgressbar")
        except:
            pass
    
    def pack(self, **kwargs):
        """包装pack方法"""
        self.frame.pack(**kwargs)
