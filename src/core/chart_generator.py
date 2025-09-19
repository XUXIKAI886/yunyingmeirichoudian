"""
图表生成模块

负责生成各种可视化图表，从原版本中提取图表生成功能。
"""

import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, List, Optional, Callable, Tuple


class ChartGenerator:
    """图表生成器"""
    
    def __init__(self, status_callback: Optional[Callable] = None):
        """
        初始化图表生成器
        
        Args:
            status_callback: 状态回调函数
        """
        self.status_callback = status_callback
        
        # 设置中文显示
        plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体
        plt.rcParams['axes.unicode_minus'] = False    # 解决负号显示问题
    
    def update_status(self, message: str) -> None:
        """更新状态"""
        if self.status_callback:
            self.status_callback(message)
        print(message, flush=True)
    
    def generate_operator_comparison_chart(self, operator_stats: pd.DataFrame, 
                                         output_dir: str) -> str:
        """
        生成运营人员抽点记录数对比图
        
        Args:
            operator_stats: 运营人员统计数据
            output_dir: 输出目录
            
        Returns:
            str: 图表文件路径
        """
        try:
            plt.figure(figsize=(10, 6))
            
            # 只包含四个运营人员，排除"其他"
            op_stats = operator_stats[operator_stats['运营人员'].isin(['杨有淇', '王郡江', '张玉莲', '彭润梅'])]
            
            if not op_stats.empty:
                colors = ['blue', 'orange', 'green', 'red']
                bars = plt.bar(op_stats['运营人员'], op_stats['抽点记录数'], 
                             color=colors[:len(op_stats)])
                plt.title('运营人员抽点记录数对比')
                plt.xlabel('运营人员')
                plt.ylabel('抽点记录数')
                plt.grid(axis='y')
                
                # 添加数据标签
                for bar in bars:
                    height = bar.get_height()
                    plt.text(bar.get_x() + bar.get_width()/2., height + 5,
                           f'{int(height)}', ha='center', va='bottom')
                
                # 保存图表
                chart_file = os.path.join(output_dir, '运营人员抽点记录数对比.png')
                plt.tight_layout()
                plt.savefig(chart_file, dpi=300, bbox_inches='tight')
                plt.close()
                
                self.update_status(f"抽点记录数对比图已保存到: {chart_file}")
                return chart_file
            else:
                self.update_status("没有找到匹配的运营人员数据，无法生成对比图表")
                return ""
                
        except Exception as e:
            self.update_status(f"生成抽点记录数对比图失败: {e}")
            return ""
    
    def generate_shop_count_comparison_chart(self, shop_counts: Dict[str, int], 
                                           output_dir: str) -> str:
        """
        生成运营人员负责店铺数量对比图
        
        Args:
            shop_counts: 各运营人员负责的店铺数量
            output_dir: 输出目录
            
        Returns:
            str: 图表文件路径
        """
        try:
            plt.figure(figsize=(10, 6))
            
            # 准备数据
            operators = ['杨有淇', '王郡江', '张玉莲', '彭润梅']
            counts = [shop_counts.get(op, 0) for op in operators]
            
            colors = ['blue', 'orange', 'green', 'red']
            bars = plt.bar(operators, counts, color=colors)
            
            plt.title('运营人员负责店铺数量对比')
            plt.xlabel('运营人员')
            plt.ylabel('店铺数量')
            plt.grid(axis='y')
            
            # 添加数据标签
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height + 2,
                        f'{int(height)}', ha='center', va='bottom')
            
            # 保存图表
            chart_file = os.path.join(output_dir, '运营人员负责店铺数量对比.png')
            plt.tight_layout()
            plt.savefig(chart_file, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.update_status(f"店铺数量对比图已保存到: {chart_file}")
            return chart_file
            
        except Exception as e:
            self.update_status(f"生成店铺数量对比图失败: {e}")
            return ""
    
    def generate_daily_trend_chart(self, daily_stats: pd.DataFrame, 
                                 output_dir: str) -> str:
        """
        生成每日抽点店铺数趋势图
        
        Args:
            daily_stats: 每日统计数据
            output_dir: 输出目录
            
        Returns:
            str: 图表文件路径
        """
        try:
            if daily_stats.empty:
                self.update_status("没有每日统计数据，无法生成趋势图")
                return ""
            
            plt.figure(figsize=(12, 6))
            
            # 按日期排序
            date_data = daily_stats.sort_values('日期')
            
            operators = ['杨有淇', '王郡江', '张玉莲', '彭润梅']
            colors = ['blue', 'orange', 'green', 'red']
            
            # 为每个运营人员绘制折线图
            for i, operator in enumerate(operators):
                op_data = date_data[date_data['运营人员'] == operator]
                if not op_data.empty:
                    plt.plot(op_data['日期'], op_data['唯一店铺数'],
                           marker='o', label=operator, color=colors[i], linewidth=2)
            
            plt.title('运营人员每日抽点店铺数趋势')
            plt.xlabel('日期')
            plt.ylabel('抽点店铺数')
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.xticks(rotation=45)
            
            # 保存图表
            trend_chart_file = os.path.join(output_dir, '运营人员每日抽点店铺数趋势.png')
            plt.tight_layout()
            plt.savefig(trend_chart_file, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.update_status(f"趋势图已保存到: {trend_chart_file}")
            return trend_chart_file
            
        except Exception as e:
            self.update_status(f"生成趋势图失败: {e}")
            return ""
    
    def generate_amount_trend_chart(self, df: pd.DataFrame, amount_col: str, 
                                  output_dir: str) -> str:
        """
        生成运营人员每日抽点金额趋势图
        
        Args:
            df: 包含金额数据的数据框
            amount_col: 金额列名
            output_dir: 输出目录
            
        Returns:
            str: 图表文件路径
        """
        try:
            df_amount = df.copy()
            df_amount[amount_col] = pd.to_numeric(df_amount[amount_col], errors='coerce').fillna(0)
            
            if not pd.api.types.is_datetime64_any_dtype(df_amount['日期']):
                df_amount['日期'] = pd.to_datetime(df_amount['日期'], errors='coerce')
            
            df_amount.dropna(subset=['日期'], inplace=True)
            
            # 按日期和运营人员分组，计算金额总和
            daily_amount_stats = df_amount.groupby([df_amount['日期'].dt.date, '运营人员'])[amount_col].sum().reset_index()
            daily_amount_stats.rename(columns={amount_col: '抽点金额'}, inplace=True)
            
            # 生成透视表
            operators = ['杨有淇', '王郡江', '张玉莲', '彭润梅']
            daily_amount_pivot = daily_amount_stats.pivot_table(
                index='日期', columns='运营人员', values='抽点金额', fill_value=0
            )
            
            for op in operators:
                if op not in daily_amount_pivot.columns:
                    daily_amount_pivot[op] = 0
            
            daily_amount_pivot = daily_amount_pivot.reset_index()
            
            # 生成图表
            plt.figure(figsize=(12, 6))
            colors = {'杨有淇': 'blue', '王郡江': 'orange', '张玉莲': 'green', '彭润梅': 'red'}
            
            for operator in operators:
                if operator in daily_amount_pivot.columns:
                    plt.plot(daily_amount_pivot['日期'], daily_amount_pivot[operator], 
                           marker='.', linestyle='-', label=operator, 
                           color=colors[operator], linewidth=2)
            
            plt.title('运营人员每日抽点金额趋势')
            plt.xlabel('日期')
            plt.ylabel('抽点金额 (元)')
            plt.legend()
            plt.grid(True, linestyle='--', alpha=0.6)
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            chart_path = os.path.join(output_dir, '运营人员每日抽点金额趋势.png')
            plt.savefig(chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.update_status(f"金额趋势图已保存到: {chart_path}")
            return chart_path
            
        except Exception as e:
            self.update_status(f"生成金额趋势图失败: {e}")
            return ""
    
    def generate_summary_chart(self, operator_stats: pd.DataFrame, 
                             daily_stats: pd.DataFrame,
                             shop_counts: Dict[str, int], 
                             output_dir: str) -> List[str]:
        """
        生成所有图表
        
        Args:
            operator_stats: 运营人员统计数据
            daily_stats: 每日统计数据
            shop_counts: 店铺数量统计
            output_dir: 输出目录
            
        Returns:
            List[str]: 生成的图表文件路径列表
        """
        generated_charts = []
        
        self.update_status("开始生成图表...")
        
        # 生成抽点记录数对比图
        chart1 = self.generate_operator_comparison_chart(operator_stats, output_dir)
        if chart1:
            generated_charts.append(chart1)
        
        # 生成店铺数量对比图
        chart2 = self.generate_shop_count_comparison_chart(shop_counts, output_dir)
        if chart2:
            generated_charts.append(chart2)
        
        # 生成每日趋势图
        chart3 = self.generate_daily_trend_chart(daily_stats, output_dir)
        if chart3:
            generated_charts.append(chart3)
        
        self.update_status(f"图表生成完成，共生成{len(generated_charts)}个图表")
        return generated_charts
    
    def set_chinese_font(self) -> None:
        """设置中文字体"""
        try:
            plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS']
            plt.rcParams['axes.unicode_minus'] = False
            self.update_status("中文字体设置成功")
        except Exception as e:
            self.update_status(f"中文字体设置失败: {e}")
    
    def get_chart_info(self, chart_path: str) -> Dict[str, any]:
        """
        获取图表信息
        
        Args:
            chart_path: 图表文件路径
            
        Returns:
            Dict[str, any]: 图表信息
        """
        if not os.path.exists(chart_path):
            return {'exists': False}
        
        file_size = os.path.getsize(chart_path)
        
        return {
            'exists': True,
            'file_path': chart_path,
            'file_size': file_size,
            'file_size_mb': file_size / (1024 * 1024)
        }
