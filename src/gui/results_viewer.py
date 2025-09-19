"""
结果展示组件

专门处理分析结果展示的组件，支持多种展示方式。
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import pandas as pd
from typing import Dict, Any, Optional


class ResultsViewer:
    """结果展示组件类"""
    
    def __init__(self, parent):
        """初始化结果展示器"""
        self.parent = parent
        self.results_data = None
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建结果展示组件"""
        self.frame = ttk.LabelFrame(self.parent, text="📋 分析结果", padding=10)
        
        # 创建Notebook来分页显示结果
        self.notebook = ttk.Notebook(self.frame)
        self.notebook.pack(fill='both', expand=True)
        
        # 概览页面
        self.overview_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.overview_frame, text="📊 概览")
        
        # 详细统计页面
        self.details_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.details_frame, text="📈 详细统计")
        
        # 每日汇总页面
        self.daily_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.daily_frame, text="📅 每日汇总")
        
        # 日志页面
        self.log_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.log_frame, text="📝 处理日志")
        
        # 创建各页面内容
        self._create_overview_content()
        self._create_details_content()
        self._create_daily_content()
        self._create_log_content()
    
    def _create_overview_content(self):
        """创建概览内容"""
        # 基础指标显示
        basic_metrics_frame = ttk.LabelFrame(self.overview_frame, text="基础统计", padding=10)
        basic_metrics_frame.pack(fill='x', pady=(0, 10))
        
        # 创建基础指标卡片
        self._create_metric_card(basic_metrics_frame, "总记录数", "total_records", 0, 0)
        self._create_metric_card(basic_metrics_frame, "杨有淇店铺", "yang_shops", 0, 1)
        self._create_metric_card(basic_metrics_frame, "王郡江店铺", "wang_shops", 0, 2)
        self._create_metric_card(basic_metrics_frame, "张玉莲店铺", "zhang_shops", 1, 0)
        self._create_metric_card(basic_metrics_frame, "彭润梅店铺", "peng_shops", 1, 1)
        
        # 配置网格权重
        for i in range(3):
            basic_metrics_frame.grid_columnconfigure(i, weight=1)
        
        # 系统信息显示
        system_info_frame = ttk.LabelFrame(self.overview_frame, text="系统信息", padding=10)
        system_info_frame.pack(fill='x', pady=(0, 10))
        
        self.system_info_text = tk.Text(
            system_info_frame, height=6, wrap='word',
            font=('Consolas', 9), bg='#f8f8f8'
        )
        self.system_info_text.pack(fill='x')
        
        # 快速操作按钮
        quick_actions_frame = ttk.LabelFrame(self.overview_frame, text="快速操作", padding=10)
        quick_actions_frame.pack(fill='x')
        
        ttk.Button(
            quick_actions_frame, text="📄 导出概览报告",
            command=self._export_overview_report
        ).pack(side='left', padx=(0, 10))
        
        ttk.Button(
            quick_actions_frame, text="📋 复制统计数据", 
            command=self._copy_overview_data
        ).pack(side='left')
    
    def _create_metric_card(self, parent, title: str, key: str, row: int, col: int):
        """创建指标卡片"""
        card_frame = ttk.LabelFrame(parent, text=title, padding=10)
        card_frame.grid(row=row, column=col, padx=10, pady=5, sticky='ew')
        
        value_label = ttk.Label(card_frame, text="--", font=('Arial', 18, 'bold'))
        value_label.pack()
        
        # 存储标签引用以便后续更新
        setattr(self, f"{key}_label", value_label)
    
    def _create_details_content(self):
        """创建详细统计内容"""
        # 创建表格显示详细统计
        columns = ('运营人员', '抽点记录数', '唯一店铺数')
        self.details_tree = ttk.Treeview(self.details_frame, columns=columns, show='headings', height=12)
        
        # 设置列标题和宽度
        for col in columns:
            self.details_tree.heading(col, text=col)
            self.details_tree.column(col, width=150, anchor='center')
        
        # 添加滚动条
        details_scrollbar = ttk.Scrollbar(self.details_frame, orient='vertical', command=self.details_tree.yview)
        self.details_tree.configure(yscrollcommand=details_scrollbar.set)
        
        # 绑定右键菜单
        self._create_details_context_menu()
        self.details_tree.bind("<Button-3>", self._show_details_context_menu)
        self.details_tree.bind("<Control-c>", self._copy_details_data)
        
        # 布局
        self.details_tree.pack(side='left', fill='both', expand=True)
        details_scrollbar.pack(side='right', fill='y')
    
    def _create_daily_content(self):
        """创建每日汇总内容"""
        # 创建每日汇总表格
        daily_columns = ('日期', '每日抽点店铺总数', '每日抽点总额')
        self.daily_tree = ttk.Treeview(self.daily_frame, columns=daily_columns, show='headings', height=15)
        
        # 设置列标题和宽度
        self.daily_tree.heading('日期', text='日期')
        self.daily_tree.heading('每日抽点店铺总数', text='每日抽点店铺总数')
        self.daily_tree.heading('每日抽点总额', text='每日抽点总额')
        
        self.daily_tree.column('日期', width=120, anchor='center')
        self.daily_tree.column('每日抽点店铺总数', width=150, anchor='center')
        self.daily_tree.column('每日抽点总额', width=150, anchor='center')
        
        # 添加滚动条
        daily_scrollbar = ttk.Scrollbar(self.daily_frame, orient='vertical', command=self.daily_tree.yview)
        self.daily_tree.configure(yscrollcommand=daily_scrollbar.set)
        
        # 绑定右键菜单
        self._create_daily_context_menu()
        self.daily_tree.bind("<Button-3>", self._show_daily_context_menu)
        self.daily_tree.bind("<Control-c>", self._copy_daily_data)
        
        # 布局
        self.daily_tree.pack(side='left', fill='both', expand=True)
        daily_scrollbar.pack(side='right', fill='y')
    
    def _create_log_content(self):
        """创建日志内容"""
        # 日志显示区域
        self.log_text = scrolledtext.ScrolledText(
            self.log_frame, height=20, wrap='word',
            font=('Consolas', 9)
        )
        self.log_text.pack(fill='both', expand=True, pady=(0, 10))
        
        # 日志操作按钮
        log_buttons_frame = ttk.Frame(self.log_frame)
        log_buttons_frame.pack(fill='x')
        
        ttk.Button(
            log_buttons_frame, text="🗑️ 清除日志",
            command=self._clear_log
        ).pack(side='left', padx=(0, 10))
        
        ttk.Button(
            log_buttons_frame, text="💾 保存日志",
            command=self._save_log
        ).pack(side='left')
    
    def display_results(self, results: Dict[str, Any]):
        """显示分析结果"""
        self.results_data = results
        
        # 更新基础概览指标
        if 'total_records' in results:
            self.total_records_label.config(text=str(results['total_records']))
        
        if 'shop_counts' in results:
            shop_counts = results['shop_counts']
            self.yang_shops_label.config(text=str(shop_counts.get('杨有淇', 0)))
            self.wang_shops_label.config(text=str(shop_counts.get('王郡江', 0)))
            self.zhang_shops_label.config(text=str(shop_counts.get('张玉莲', 0)))
            self.peng_shops_label.config(text=str(shop_counts.get('彭润梅', 0)))
        
        # 更新系统信息
        self._update_system_info(results)
        
        # 更新详细统计表格
        if 'operator_stats' in results:
            self._update_details_table(results['operator_stats'])
        
        # 更新每日汇总表格
        if 'daily_summary' in results:
            self._update_daily_table(results['daily_summary'])
    
    def _update_system_info(self, results: Dict[str, Any]):
        """更新系统信息显示"""
        info_text = f"""
运营每日抽点店铺统计系统 - 重构版 v2.0

📊 分析结果摘要:
• 总记录数: {results.get('total_records', 0):,} 条
• 生成图表: {len(results.get('generated_charts', []))} 个
• 详细明细: {len(results.get('detail_files', []))} 个文件
• 金额数据: {'有' if results.get('has_amount_data', False) else '无'}
• 金额列名: {results.get('amount_column', '无')}

🏗️ 系统架构: 模块化重构版本
⏱️  处理完成: 所有数据已成功处理并保存
        """
        
        self.system_info_text.delete('1.0', tk.END)
        self.system_info_text.insert('1.0', info_text.strip())
        self.system_info_text.config(state='disabled')
    
    def _update_details_table(self, operator_stats: pd.DataFrame):
        """更新详细统计表格"""
        # 清空现有数据
        for item in self.details_tree.get_children():
            self.details_tree.delete(item)
        
        # 插入新数据
        for _, row in operator_stats.iterrows():
            self.details_tree.insert('', 'end', values=(
                row['运营人员'],
                f"{row['抽点记录数']:,}",
                f"{row['唯一店铺数']:,}"
            ))
    
    def _update_daily_table(self, daily_summary: Dict[str, Any]):
        """更新每日汇总表格"""
        # 清空现有数据
        for item in self.daily_tree.get_children():
            self.daily_tree.delete(item)
        
        # 插入新数据
        if 'data' in daily_summary and not daily_summary['data'].empty:
            daily_data = daily_summary['data']
            has_amount_data = daily_summary.get('has_amount_data', False)
            
            for _, row in daily_data.iterrows():
                date_str = str(row['日期'])
                shops_count = f"{row['每日抽点店铺总数']:,}"
                
                if has_amount_data:
                    amount = row['每日抽点总额']
                    if pd.isna(amount):
                        amount_str = "0.00"
                    elif amount >= 10000:
                        amount_str = f"{amount/10000:.2f}万"
                    else:
                        amount_str = f"{amount:.2f}"
                else:
                    amount_str = "无数据"
                
                self.daily_tree.insert('', 'end', values=(
                    date_str, shops_count, amount_str
                ))
    
    def add_log_message(self, message: str):
        """添加日志消息"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, formatted_message)
        self.log_text.see(tk.END)
    
    def clear_results(self):
        """清除所有结果显示"""
        # 清除基础指标
        self.total_records_label.config(text="--")
        self.yang_shops_label.config(text="--")
        self.wang_shops_label.config(text="--")
        self.zhang_shops_label.config(text="--")
        self.peng_shops_label.config(text="--")
        
        # 清除系统信息
        self.system_info_text.config(state='normal')
        self.system_info_text.delete('1.0', tk.END)
        self.system_info_text.config(state='disabled')
        
        # 清除表格数据
        for item in self.details_tree.get_children():
            self.details_tree.delete(item)
        
        for item in self.daily_tree.get_children():
            self.daily_tree.delete(item)
        
        # 清除日志
        self.log_text.delete('1.0', tk.END)
        
        # 重置结果数据
        self.results_data = None
    
    def _create_details_context_menu(self):
        """创建详细统计右键菜单"""
        self.details_context_menu = tk.Menu(self.parent, tearoff=0)
        self.details_context_menu.add_command(label="复制选中行", command=self._copy_selected_details)
        self.details_context_menu.add_command(label="复制所有数据", command=self._copy_all_details)
        self.details_context_menu.add_separator()
        self.details_context_menu.add_command(label="导出为CSV", command=self._export_details_csv)
    
    def _create_daily_context_menu(self):
        """创建每日汇总右键菜单"""
        self.daily_context_menu = tk.Menu(self.parent, tearoff=0)
        self.daily_context_menu.add_command(label="复制选中行", command=self._copy_selected_daily)
        self.daily_context_menu.add_command(label="复制所有数据", command=self._copy_all_daily)
        self.daily_context_menu.add_separator()
        self.daily_context_menu.add_command(label="导出为CSV", command=self._export_daily_csv)
    
    # 右键菜单相关方法的简化实现
    def _show_details_context_menu(self, event):
        """显示详细统计右键菜单"""
        try:
            self.details_context_menu.post(event.x_root, event.y_root)
        except:
            pass
    
    def _show_daily_context_menu(self, event):
        """显示每日汇总右键菜单"""
        try:
            self.daily_context_menu.post(event.x_root, event.y_root)
        except:
            pass
    
    def _copy_details_data(self, event=None):
        """复制详细统计数据"""
        self._copy_selected_details()
    
    def _copy_daily_data(self, event=None):
        """复制每日汇总数据"""
        self._copy_selected_daily()
    
    def _copy_selected_details(self):
        """复制选中的详细统计数据"""
        try:
            selection = self.details_tree.selection()
            if selection:
                data = []
                for item in selection:
                    values = self.details_tree.item(item, 'values')
                    data.append('\t'.join(str(v) for v in values))
                
                self.parent.clipboard_clear()
                self.parent.clipboard_append('\n'.join(data))
                messagebox.showinfo("成功", f"已复制 {len(data)} 行数据")
        except Exception as e:
            messagebox.showerror("错误", f"复制失败: {e}")
    
    def _copy_selected_daily(self):
        """复制选中的每日汇总数据"""
        try:
            selection = self.daily_tree.selection()
            if selection:
                data = []
                for item in selection:
                    values = self.daily_tree.item(item, 'values')
                    data.append('\t'.join(str(v) for v in values))
                
                self.parent.clipboard_clear()
                self.parent.clipboard_append('\n'.join(data))
                messagebox.showinfo("成功", f"已复制 {len(data)} 行数据")
        except Exception as e:
            messagebox.showerror("错误", f"复制失败: {e}")
    
    def _copy_all_details(self):
        """复制所有详细统计数据"""
        # 简化实现
        messagebox.showinfo("提示", "功能开发中...")
    
    def _copy_all_daily(self):
        """复制所有每日汇总数据"""
        # 简化实现
        messagebox.showinfo("提示", "功能开发中...")
    
    def _export_details_csv(self):
        """导出详细统计为CSV"""
        # 简化实现
        messagebox.showinfo("提示", "功能开发中...")
    
    def _export_daily_csv(self):
        """导出每日汇总为CSV"""
        # 简化实现
        messagebox.showinfo("提示", "功能开发中...")
    
    def _export_overview_report(self):
        """导出概览报告"""
        # 简化实现
        messagebox.showinfo("提示", "功能开发中...")
    
    def _copy_overview_data(self):
        """复制概览数据"""
        # 简化实现
        messagebox.showinfo("提示", "功能开发中...")
    
    def _clear_log(self):
        """清除日志"""
        self.log_text.delete('1.0', tk.END)
    
    def _save_log(self):
        """保存日志"""
        # 简化实现
        messagebox.showinfo("提示", "功能开发中...")
    
    def pack(self, **kwargs):
        """包装pack方法"""
        self.frame.pack(**kwargs)
