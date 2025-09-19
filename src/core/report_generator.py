"""
报告生成模块

负责整合数据处理、Excel处理和图表生成，生成完整的分析报告。
"""

import os
import pandas as pd
from typing import Dict, List, Optional, Callable, Tuple
from core.data_processor import DataProcessor
from core.excel_handler import ExcelHandler
from core.chart_generator import ChartGenerator
from utils.file_utils import FileUtils


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self, progress_callback: Optional[Callable] = None, 
                 status_callback: Optional[Callable] = None):
        """
        初始化报告生成器
        
        Args:
            progress_callback: 进度回调函数
            status_callback: 状态回调函数
        """
        self.progress_callback = progress_callback
        self.status_callback = status_callback
        
        # 初始化子模块
        self.data_processor = DataProcessor(progress_callback, status_callback)
        self.excel_handler = ExcelHandler(status_callback)
        self.chart_generator = ChartGenerator(status_callback)
        
        # 存储处理结果
        self.results = {}
    
    def update_progress(self, progress: int) -> None:
        """更新进度"""
        if self.progress_callback:
            self.progress_callback(progress)
    
    def update_status(self, message: str) -> None:
        """更新状态"""
        if self.status_callback:
            self.status_callback(message)
        print(message, flush=True)
    
    def generate_complete_report(self, yang_file: str, wang_file: str, zhang_file: str, peng_file: str,
                               excel_file: str, output_dir: str, match_mode: str = "name") -> Dict[str, any]:
        """
        生成完整的分析报告
        
        Args:
            yang_file: 杨有淇文件路径 (商家名称文件或门店ID文件)
            wang_file: 王郡江文件路径 (商家名称文件或门店ID文件)
            zhang_file: 张玉莲文件路径 (商家名称文件或门店ID文件)
            peng_file: 彭润梅文件路径 (商家名称文件或门店ID文件)
            excel_file: Excel数据文件路径
            output_dir: 输出目录路径
            match_mode: 匹配模式 ("name" 为商家名称匹配, "id" 为门店ID匹配)
            
        Returns:
            Dict[str, any]: 完整的分析结果
        """
        try:
            # 创建输出目录
            FileUtils.ensure_output_dir(output_dir)
            
            # 步骤1: 根据匹配模式读取文件 (0-20%)
            mode_desc = "商家名称" if match_mode == "name" else "门店ID"
            self.update_status(f"开始读取{mode_desc}文件...")
            self.update_progress(5)
            
            file_paths = {
                'yang_file': yang_file,
                'wang_file': wang_file,
                'zhang_file': zhang_file,
                'peng_file': peng_file
            }
            
            if match_mode == "name":
                # 商家名称匹配模式 - 读取商家名称列表
                shop_lists = {
                    '杨有淇': FileUtils.read_shop_list(yang_file),
                    '王郡江': FileUtils.read_shop_list(wang_file),  
                    '张玉莲': FileUtils.read_shop_list(zhang_file),
                    '彭润梅': FileUtils.read_shop_list(peng_file)
                }
                store_id_lists = None
                
                for operator, shops in shop_lists.items():
                    self.update_status(f"{operator}负责的商家数量: {len(shops)}")
            else:
                # 门店ID匹配模式 - 读取门店ID列表
                store_id_lists = self.data_processor.load_store_id_lists(file_paths)
                shop_lists = {}  # 名称匹配模式下不需要
                
            self.update_progress(20)
            
            # 步骤2: 读取Excel文件 (20-40%)
            self.update_status("开始读取Excel文件...")
            self.update_progress(25)
            
            df = FileUtils.read_excel_file(excel_file)
            self.update_status(f"成功读取Excel文件，共{len(df)}行数据")
            self.update_progress(40)
            
            # 步骤3: 数据预处理 (40-60%)
            self.update_status("开始数据预处理...")
            
            # 智能识别和重命名列
            column_mapping = self.data_processor.identify_columns(df)
            df = self.data_processor.clean_and_prepare_data(df, column_mapping)
            self.update_progress(50)
            
            # 分配运营人员
            df = self.data_processor.assign_operators(df, shop_lists, match_mode, store_id_lists)
            self.update_progress(60)
            
            # 步骤4: 数据分析 (60-80%)
            self.update_status("开始数据分析...")
            
            # 计算基础统计
            operator_stats = self.data_processor.calculate_basic_statistics(df)
            self.update_progress(65)
            
            # 计算每日统计
            daily_stats = self.data_processor.calculate_daily_statistics(df)
            self.update_progress(70)
            
            # 检测金额列
            amount_col = self.data_processor.detect_amount_columns(df)
            self.update_progress(75)
            
            # 计算每日汇总统计
            daily_summary = self._calculate_daily_summary(df, daily_stats, amount_col)
            self.update_progress(80)
            
            # 步骤5: 生成报告和图表 (80-100%)
            self.update_status("开始生成报告和图表...")
            
            # 保存Excel报告
            self._save_excel_reports(operator_stats, daily_stats, df, amount_col, output_dir)
            self.update_progress(90)
            
            # 生成图表
            shop_counts = {operator: len(shops) for operator, shops in shop_lists.items()}
            generated_charts = self.chart_generator.generate_summary_chart(
                operator_stats, daily_stats, shop_counts, output_dir
            )
            
            # 如果有金额数据，生成金额趋势图
            if amount_col:
                amount_chart = self.chart_generator.generate_amount_trend_chart(df, amount_col, output_dir)
                if amount_chart:
                    generated_charts.append(amount_chart)
            
            self.update_progress(95)
            
            # 生成详细明细表
            detail_files = self.excel_handler.generate_daily_details(df, output_dir)
            self.update_progress(100)
            
            # 存储结果
            self.results = {
                'operator_stats': operator_stats,
                'daily_stats': daily_stats,
                'daily_summary': daily_summary,
                'shop_counts': shop_counts,
                'total_records': len(df),
                'generated_charts': generated_charts,
                'detail_files': detail_files,
                'has_amount_data': amount_col is not None,
                'amount_column': amount_col
            }
            
            self.update_status("数据分析完成!")
            return self.results
            
        except Exception as e:
            self.update_status(f"生成报告过程中发生错误: {e}")
            raise e
    
    def _save_excel_reports(self, operator_stats: pd.DataFrame, daily_stats: pd.DataFrame,
                          df: pd.DataFrame, amount_col: Optional[str], output_dir: str) -> None:
        """保存Excel报告"""
        # 保存基础统计
        self.excel_handler.save_basic_statistics(operator_stats, output_dir)
        
        # 保存每日统计
        if not daily_stats.empty:
            self.excel_handler.save_daily_statistics(daily_stats, output_dir)
        
        # 保存金额统计
        if amount_col:
            self.excel_handler.save_amount_statistics(df, amount_col, output_dir)
    
    def _calculate_daily_summary(self, df: pd.DataFrame, daily_stats: pd.DataFrame, 
                               amount_col: Optional[str]) -> Dict[str, any]:
        """计算每日汇总统计"""
        try:
            daily_summary = {}
            
            # 根据日期列类型进行分组
            if pd.api.types.is_datetime64_any_dtype(df['日期']):
                # 按日期分组计算每日店铺总数
                daily_shop_counts = df.groupby(df['日期'].dt.date)['店铺名称'].nunique().reset_index()
                daily_shop_counts.columns = ['日期', '每日抽点店铺总数']
                
                # 如果有金额列，计算每日金额总和
                if amount_col:
                    df_amount = df.copy()
                    df_amount[amount_col] = pd.to_numeric(df_amount[amount_col], errors='coerce')
                    daily_amounts = df_amount.groupby(df_amount['日期'].dt.date)[amount_col].sum().reset_index()
                    daily_amounts.columns = ['日期', '每日抽点总额']
                    daily_summary_df = pd.merge(daily_shop_counts, daily_amounts, on='日期', how='outer')
                else:
                    daily_summary_df = daily_shop_counts
                    daily_summary_df['每日抽点总额'] = 0
            else:
                # 直接使用原始日期分组
                daily_shop_counts = df.groupby('日期')['店铺名称'].nunique().reset_index()
                daily_shop_counts.columns = ['日期', '每日抽点店铺总数']
                
                if amount_col:
                    df_amount = df.copy()
                    df_amount[amount_col] = pd.to_numeric(df_amount[amount_col], errors='coerce')
                    daily_amounts = df_amount.groupby('日期')[amount_col].sum().reset_index()
                    daily_amounts.columns = ['日期', '每日抽点总额']
                    daily_summary_df = pd.merge(daily_shop_counts, daily_amounts, on='日期', how='outer')
                else:
                    daily_summary_df = daily_shop_counts
                    daily_summary_df['每日抽点总额'] = 0
            
            # 转换为字典格式便于GUI显示
            daily_summary = {
                'data': daily_summary_df,
                'total_shops': daily_summary_df['每日抽点店铺总数'].sum(),
                'total_amount': daily_summary_df['每日抽点总额'].sum(),
                'has_amount_data': amount_col is not None,
                'amount_column': amount_col
            }
            
            self.update_status(f"每日汇总统计计算完成，共{len(daily_summary_df)}天数据")
            return daily_summary
            
        except Exception as e:
            self.update_status(f"计算每日汇总统计失败: {e}")
            return {
                'data': pd.DataFrame(),
                'total_shops': 0,
                'total_amount': 0,
                'has_amount_data': False,
                'amount_column': None
            }
    
    def get_results_summary(self) -> Dict[str, any]:
        """获取结果摘要"""
        if not self.results:
            return {'status': 'no_results'}
        
        summary = {
            'status': 'completed',
            'total_records': self.results.get('total_records', 0),
            'shop_counts': self.results.get('shop_counts', {}),
            'charts_generated': len(self.results.get('generated_charts', [])),
            'detail_files_generated': len(self.results.get('detail_files', [])),
            'has_amount_data': self.results.get('has_amount_data', False),
            'amount_column': self.results.get('amount_column')
        }
        
        return summary
