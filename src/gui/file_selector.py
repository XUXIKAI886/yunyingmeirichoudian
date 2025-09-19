"""
文件选择组件

从主GUI窗口中提取的文件选择功能，职责单一。
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from typing import Dict


class FileSelector:
    """文件选择组件类"""
    
    def __init__(self, parent):
        """初始化文件选择器"""
        self.parent = parent
        
        # 匹配方式选择变量
        self.match_mode_var = tk.StringVar(value="name")  # "name" 或 "id"
        
        # 商家名称文件路径变量
        self.yang_file_var = tk.StringVar()
        self.wang_file_var = tk.StringVar()
        self.zhang_file_var = tk.StringVar()
        self.peng_file_var = tk.StringVar()
        
        # 门店ID文件路径变量
        self.yang_id_file_var = tk.StringVar()
        self.wang_id_file_var = tk.StringVar()
        self.zhang_id_file_var = tk.StringVar()
        self.peng_id_file_var = tk.StringVar()
        
        # 其他文件路径变量
        self.excel_file_var = tk.StringVar()
        self.output_dir_var = tk.StringVar()
        
        # 设置固定的商家名称文件路径
        self.yang_file_var.set(r"E:\Desktop\每日登记数据源\杨有淇店铺.txt")
        self.wang_file_var.set(r"E:\Desktop\每日登记数据源\王郡江店铺.txt") 
        self.zhang_file_var.set(r"E:\Desktop\每日登记数据源\张玉莲店铺.txt")
        self.peng_file_var.set(r"E:\Desktop\每日登记数据源\彭润梅店铺.txt")
        
        # 设置固定的门店ID文件路径
        self.yang_id_file_var.set(r"E:\Desktop\每日登记数据源\杨有淇门店ID.txt")
        self.wang_id_file_var.set(r"E:\Desktop\每日登记数据源\王郡江门店ID.txt")
        self.zhang_id_file_var.set(r"E:\Desktop\每日登记数据源\张玉莲门店ID.txt")
        self.peng_id_file_var.set(r"E:\Desktop\每日登记数据源\彭润梅门店ID.txt")
        
        # 设置默认输出目录
        self.output_dir_var.set(os.path.join(os.getcwd(), "data", "output"))
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建文件选择组件"""
        self.frame = ttk.LabelFrame(self.parent, text="📁 文件选择", padding=10)
        
        current_row = 0
        
        # 匹配方式选择
        mode_frame = ttk.LabelFrame(self.frame, text="🎯 匹配方式选择", padding=5)
        mode_frame.grid(row=current_row, column=0, columnspan=3, sticky='ew', pady=(0, 10))
        current_row += 1
        
        ttk.Radiobutton(
            mode_frame, text="📝 商家名称匹配 (当前默认)", 
            variable=self.match_mode_var, value="name",
            command=self._on_match_mode_change
        ).pack(side='left', padx=(0, 20))
        
        ttk.Radiobutton(
            mode_frame, text="🆔 门店ID匹配 (精确匹配)", 
            variable=self.match_mode_var, value="id",
            command=self._on_match_mode_change
        ).pack(side='left')
        
        # 商家名称文件选择区域
        self.name_files_frame = ttk.LabelFrame(self.frame, text="📝 商家名称文件", padding=5)
        self.name_files_frame.grid(row=current_row, column=0, columnspan=3, sticky='ew', pady=(0, 5))
        current_row += 1
        
        self._create_name_file_widgets()
        
        # 门店ID文件选择区域  
        self.id_files_frame = ttk.LabelFrame(self.frame, text="🆔 门店ID文件", padding=5)
        self.id_files_frame.grid(row=current_row, column=0, columnspan=3, sticky='ew', pady=(0, 5))
        current_row += 1
        
        self._create_id_file_widgets()
        
        # Excel数据文件
        ttk.Label(self.frame, text="Excel数据文件:").grid(row=current_row, column=0, sticky='w', pady=2)
        ttk.Entry(self.frame, textvariable=self.excel_file_var, width=55).grid(row=current_row, column=1, padx=5, pady=2)
        ttk.Button(
            self.frame, text="浏览",
            command=lambda: self._browse_file(
                self.excel_file_var, "选择Excel数据文件",
                [("Excel文件", "*.xlsx;*.xls"), ("所有文件", "*.*")]
            )
        ).grid(row=current_row, column=2, pady=2)
        current_row += 1
        
        # 输出目录
        ttk.Label(self.frame, text="输出目录:").grid(row=current_row, column=0, sticky='w', pady=2)
        ttk.Entry(self.frame, textvariable=self.output_dir_var, width=55).grid(row=current_row, column=1, padx=5, pady=2)
        ttk.Button(self.frame, text="浏览", command=self._browse_directory).grid(row=current_row, column=2, pady=2)
        current_row += 1
        
        # 控制按钮
        control_frame = ttk.Frame(self.frame)
        control_frame.grid(row=current_row, column=0, columnspan=3, pady=(10, 0), sticky='w')
        
        ttk.Button(
            control_frame, text="📄 加载示例Excel",
            command=self._load_example_data
        ).pack(side='left', padx=(0, 10))
        
        ttk.Button(
            control_frame, text="🗑️ 清除Excel路径",
            command=self._clear_paths
        ).pack(side='left')
        
        # 初始化显示状态
        self._on_match_mode_change()
    
    def _create_name_file_widgets(self):
        """创建商家名称文件选择组件"""
        # 杨有淇商家名称文件
        ttk.Label(self.name_files_frame, text="杨有淇商家文件: 📌").grid(row=0, column=0, sticky='w', pady=2)
        yang_name_entry = ttk.Entry(self.name_files_frame, textvariable=self.yang_file_var, width=50, state='readonly')
        yang_name_entry.grid(row=0, column=1, padx=5, pady=2)
        ttk.Button(
            self.name_files_frame, text="更改",
            command=lambda: self._browse_file(
                self.yang_file_var, "选择杨有淇商家名称文件",
                [("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
        ).grid(row=0, column=2, pady=2)
        
        # 王郡江商家名称文件
        ttk.Label(self.name_files_frame, text="王郡江商家文件: 📌").grid(row=1, column=0, sticky='w', pady=2)
        wang_name_entry = ttk.Entry(self.name_files_frame, textvariable=self.wang_file_var, width=50, state='readonly')
        wang_name_entry.grid(row=1, column=1, padx=5, pady=2)
        ttk.Button(
            self.name_files_frame, text="更改",
            command=lambda: self._browse_file(
                self.wang_file_var, "选择王郡江商家名称文件",
                [("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
        ).grid(row=1, column=2, pady=2)
        
        # 张玉莲商家名称文件
        ttk.Label(self.name_files_frame, text="张玉莲商家文件: 📌").grid(row=2, column=0, sticky='w', pady=2)
        zhang_name_entry = ttk.Entry(self.name_files_frame, textvariable=self.zhang_file_var, width=50, state='readonly')
        zhang_name_entry.grid(row=2, column=1, padx=5, pady=2)
        ttk.Button(
            self.name_files_frame, text="更改",
            command=lambda: self._browse_file(
                self.zhang_file_var, "选择张玉莲商家名称文件",
                [("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
        ).grid(row=2, column=2, pady=2)
        
        # 彭润梅商家名称文件
        ttk.Label(self.name_files_frame, text="彭润梅商家文件: 📌").grid(row=3, column=0, sticky='w', pady=2)
        peng_name_entry = ttk.Entry(self.name_files_frame, textvariable=self.peng_file_var, width=50, state='readonly')
        peng_name_entry.grid(row=3, column=1, padx=5, pady=2)
        ttk.Button(
            self.name_files_frame, text="更改",
            command=lambda: self._browse_file(
                self.peng_file_var, "选择彭润梅商家名称文件",
                [("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
        ).grid(row=3, column=2, pady=2)
    
    def _create_id_file_widgets(self):
        """创建门店ID文件选择组件"""
        # 杨有淇门店ID文件
        ttk.Label(self.id_files_frame, text="杨有淇门店ID: 📌").grid(row=0, column=0, sticky='w', pady=2)
        yang_id_entry = ttk.Entry(self.id_files_frame, textvariable=self.yang_id_file_var, width=50, state='readonly')
        yang_id_entry.grid(row=0, column=1, padx=5, pady=2)
        ttk.Button(
            self.id_files_frame, text="更改",
            command=lambda: self._browse_file(
                self.yang_id_file_var, "选择杨有淇门店ID文件",
                [("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
        ).grid(row=0, column=2, pady=2)
        
        # 王郡江门店ID文件
        ttk.Label(self.id_files_frame, text="王郡江门店ID: 📌").grid(row=1, column=0, sticky='w', pady=2)
        wang_id_entry = ttk.Entry(self.id_files_frame, textvariable=self.wang_id_file_var, width=50, state='readonly')
        wang_id_entry.grid(row=1, column=1, padx=5, pady=2)
        ttk.Button(
            self.id_files_frame, text="更改",
            command=lambda: self._browse_file(
                self.wang_id_file_var, "选择王郡江门店ID文件",
                [("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
        ).grid(row=1, column=2, pady=2)
        
        # 张玉莲门店ID文件
        ttk.Label(self.id_files_frame, text="张玉莲门店ID: 📌").grid(row=2, column=0, sticky='w', pady=2)
        zhang_id_entry = ttk.Entry(self.id_files_frame, textvariable=self.zhang_id_file_var, width=50, state='readonly')
        zhang_id_entry.grid(row=2, column=1, padx=5, pady=2)
        ttk.Button(
            self.id_files_frame, text="更改",
            command=lambda: self._browse_file(
                self.zhang_id_file_var, "选择张玉莲门店ID文件",
                [("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
        ).grid(row=2, column=2, pady=2)
        
        # 彭润梅门店ID文件
        ttk.Label(self.id_files_frame, text="彭润梅门店ID: 📌").grid(row=3, column=0, sticky='w', pady=2)
        peng_id_entry = ttk.Entry(self.id_files_frame, textvariable=self.peng_id_file_var, width=50, state='readonly')
        peng_id_entry.grid(row=3, column=1, padx=5, pady=2)
        ttk.Button(
            self.id_files_frame, text="更改",
            command=lambda: self._browse_file(
                self.peng_id_file_var, "选择彭润梅门店ID文件",
                [("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
        ).grid(row=3, column=2, pady=2)
    
    def _on_match_mode_change(self):
        """处理匹配方式改变"""
        mode = self.match_mode_var.get()
        
        if mode == "name":
            # 显示商家名称文件区域，隐藏门店ID文件区域
            self.name_files_frame.grid()
            self.id_files_frame.grid_remove()
        else:  # mode == "id"
            # 隐藏商家名称文件区域，显示门店ID文件区域
            self.name_files_frame.grid_remove()
            self.id_files_frame.grid()
    
    def _browse_file(self, var: tk.StringVar, title: str, filetypes: list):
        """浏览文件"""
        filename = filedialog.askopenfilename(title=title, filetypes=filetypes)
        if filename:
            var.set(filename)
    
    def _browse_directory(self):
        """浏览目录"""
        directory = filedialog.askdirectory(title="选择输出目录")
        if directory:
            self.output_dir_var.set(directory)
    
    def _load_example_data(self):
        """加载示例Excel数据路径"""
        base_dir = os.path.join(os.getcwd(), "data", "input")
        
        # 只设置示例Excel文件路径，店铺文件路径已经固定
        self.excel_file_var.set(os.path.join(base_dir, "抽点明细数据.xlsx"))
        
        messagebox.showinfo("示例数据", "已加载示例Excel文件路径！\n\n店铺文件路径已固定，无需更改。\n请确保data/input目录下有抽点明细数据.xlsx文件。")
    
    def _clear_paths(self):
        """清除Excel文件路径（保留固定的店铺文件路径）"""
        # 保留固定的店铺文件路径，只清除Excel文件路径
        self.excel_file_var.set("")
        # 输出目录重置为默认值
        self.output_dir_var.set(os.path.join(os.getcwd(), "data", "output"))
    
    def validate_inputs(self) -> bool:
        """验证输入"""
        mode = self.match_mode_var.get()
        
        # 根据匹配方式检查不同的文件
        if mode == "name":
            # 商家名称匹配模式
            files_to_check = [
                (self.yang_file_var.get(), "杨有淇商家名称文件"),
                (self.wang_file_var.get(), "王郡江商家名称文件"),
                (self.zhang_file_var.get(), "张玉莲商家名称文件"),
                (self.peng_file_var.get(), "彭润梅商家名称文件")
            ]
        else:  # mode == "id"
            # 门店ID匹配模式
            files_to_check = [
                (self.yang_id_file_var.get(), "杨有淇门店ID文件"),
                (self.wang_id_file_var.get(), "王郡江门店ID文件"),
                (self.zhang_id_file_var.get(), "张玉莲门店ID文件"),
                (self.peng_id_file_var.get(), "彭润梅门店ID文件")
            ]
        
        # 检查Excel文件和输出目录
        files_to_check.append((self.excel_file_var.get(), "Excel数据文件"))
        
        # 检查是否选择了所有必需的文件
        for file_path, file_name in files_to_check:
            if not file_path:
                messagebox.showerror("错误", f"请选择{file_name}")
                return False
        
        # 检查输出目录
        if not self.output_dir_var.get():
            messagebox.showerror("错误", "请选择输出目录")
            return False
        
        # 检查文件是否存在
        for file_path, file_name in files_to_check:
            if not os.path.exists(file_path):
                messagebox.showerror("错误", f"{file_name}不存在: {file_path}")
                return False
        
        return True
    
    def get_file_paths(self) -> Dict[str, str]:
        """获取所有文件路径"""
        mode = self.match_mode_var.get()
        
        base_paths = {
            'match_mode': mode,
            'excel_file': self.excel_file_var.get(),
            'output_dir': self.output_dir_var.get()
        }
        
        if mode == "name":
            # 商家名称匹配模式
            base_paths.update({
                'yang_file': self.yang_file_var.get(),
                'wang_file': self.wang_file_var.get(),
                'zhang_file': self.zhang_file_var.get(),
                'peng_file': self.peng_file_var.get()
            })
        else:  # mode == "id"
            # 门店ID匹配模式
            base_paths.update({
                'yang_file': self.yang_id_file_var.get(),
                'wang_file': self.wang_id_file_var.get(),
                'zhang_file': self.zhang_id_file_var.get(),
                'peng_file': self.peng_id_file_var.get()
            })
        
        return base_paths
    
    def get_output_directory(self) -> str:
        """获取输出目录路径"""
        return self.output_dir_var.get()
    
    def pack(self, **kwargs):
        """包装pack方法"""
        self.frame.pack(**kwargs)
