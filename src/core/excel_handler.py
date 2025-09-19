"""
Excel文件处理模块

专门处理Excel文件的读取、写入和格式化，从原版本中提取Excel相关功能。
"""

import os
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from typing import Dict, List, Optional, Callable
from utils.file_utils import FileUtils


class ExcelHandler:
    """Excel处理器"""
    
    def __init__(self, status_callback: Optional[Callable] = None):
        """
        初始化Excel处理器
        
        Args:
            status_callback: 状态回调函数
        """
        self.status_callback = status_callback
    
    def update_status(self, message: str) -> None:
        """更新状态"""
        if self.status_callback:
            self.status_callback(message)
        print(message, flush=True)
    
    def save_basic_statistics(self, operator_stats: pd.DataFrame, output_dir: str) -> str:
        """
        保存基础统计结果
        
        Args:
            operator_stats: 运营人员统计数据
            output_dir: 输出目录
            
        Returns:
            str: 保存的文件路径
        """
        output_file = os.path.join(output_dir, '运营人员抽点统计.xlsx')
        FileUtils.save_dataframe_to_excel(operator_stats, output_file)
        self.update_status(f"基础统计结果已保存到: {output_file}")
        return output_file
    
    def save_daily_statistics(self, daily_stats: pd.DataFrame, output_dir: str) -> str:
        """
        保存每日统计结果
        
        Args:
            daily_stats: 每日统计数据
            output_dir: 输出目录
            
        Returns:
            str: 保存的文件路径
        """
        daily_output_file = os.path.join(output_dir, '运营人员每日抽点统计.xlsx')
        FileUtils.save_dataframe_to_excel(daily_stats, daily_output_file)
        self.update_status(f"每日统计结果已保存到: {daily_output_file}")
        return daily_output_file
    
    def save_amount_statistics(self, df: pd.DataFrame, amount_col: str, output_dir: str) -> str:
        """
        保存金额统计结果
        
        Args:
            df: 包含金额数据的数据框
            amount_col: 金额列名
            output_dir: 输出目录
            
        Returns:
            str: 保存的文件路径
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
            daily_amount_pivot = daily_amount_pivot[['日期'] + operators]
            
            excel_path = os.path.join(output_dir, '运营人员每日抽点金额统计.xlsx')
            daily_amount_pivot.to_excel(excel_path, index=False, float_format="%.2f")
            self.update_status(f"金额统计结果已保存到: {excel_path}")
            
            return excel_path
            
        except Exception as e:
            self.update_status(f"保存金额统计失败: {e}")
            return ""
    
    def generate_daily_details(self, df: pd.DataFrame, output_dir: str) -> List[str]:
        """
        生成每日抽点店铺明细表
        
        Args:
            df: 数据框
            output_dir: 输出目录
            
        Returns:
            List[str]: 生成的文件路径列表
        """
        generated_files = []
        all_operators = ["杨有淇", "王郡江", "张玉莲", "彭润梅", "其他"]
        
        for operator in all_operators:
            try:
                # 获取此运营人员的数据
                operator_data = df[df['运营人员'] == operator].copy()
                
                if len(operator_data) == 0:
                    self.update_status(f"{operator}没有匹配记录，跳过生成明细")
                    continue
                
                # 确保日期列格式化为日期
                if pd.api.types.is_datetime64_any_dtype(operator_data['日期']):
                    operator_data['日期'] = operator_data['日期'].dt.date
                
                # 按日期分组，获取每天抽点的店铺列表
                daily_shops = {}
                for date, group in operator_data.groupby('日期'):
                    # 获取该日期下的唯一店铺
                    shops = group['店铺名称'].unique().tolist()
                    daily_shops[date] = shops
                
                # 创建Excel工作簿
                wb = Workbook()
                ws = wb.active
                ws.title = f"{operator}每日抽点明细"
                
                # 设置标题
                ws.merge_cells('A1:C1')
                ws['A1'] = f"{operator}每日抽点店铺明细"
                ws['A1'].font = Font(size=14, bold=True)
                ws['A1'].alignment = Alignment(horizontal='center')
                
                # 设置表头
                headers = ['日期', '抽点店铺数', '抽点店铺明细']
                for col, header in enumerate(headers, 1):
                    ws.cell(row=2, column=col).value = header
                    ws.cell(row=2, column=col).font = Font(bold=True)
                    ws.cell(row=2, column=col).fill = PatternFill(
                        start_color="DDEBF7", end_color="DDEBF7", fill_type="solid"
                    )
                
                # 填充数据
                row = 3
                for date in sorted(daily_shops.keys()):
                    shops = daily_shops[date]
                    ws.cell(row=row, column=1).value = str(date)
                    ws.cell(row=row, column=2).value = len(shops)
                    ws.cell(row=row, column=3).value = "、".join(shops)
                    row += 1
                
                # 调整列宽
                ws.column_dimensions['A'].width = 15
                ws.column_dimensions['B'].width = 12
                ws.column_dimensions['C'].width = 80
                
                # 保存文件
                detail_file = os.path.join(output_dir, f'{operator}每日抽点店铺明细.xlsx')
                wb.save(detail_file)
                generated_files.append(detail_file)
                self.update_status(f"{operator}每日抽点店铺明细已保存到: {detail_file}")
                
            except Exception as e:
                self.update_status(f"生成{operator}明细失败: {e}")
        
        return generated_files
    
    def validate_excel_structure(self, df: pd.DataFrame) -> Dict[str, any]:
        """
        验证Excel文件结构
        
        Args:
            df: 数据框
            
        Returns:
            Dict[str, any]: 验证结果
        """
        validation_result = {
            'valid': True,
            'issues': [],
            'suggestions': []
        }
        
        # 检查数据是否为空
        if df.empty:
            validation_result['valid'] = False
            validation_result['issues'].append("Excel文件为空")
            return validation_result
        
        # 检查列数
        if len(df.columns) < 2:
            validation_result['valid'] = False
            validation_result['issues'].append("Excel文件列数少于2列，至少需要日期和店铺名称列")
        
        # 检查数据行数
        if len(df) < 1:
            validation_result['valid'] = False
            validation_result['issues'].append("Excel文件没有数据行")
        
        # 检查是否有可识别的日期列
        date_columns = [col for col in df.columns if any(
            keyword in str(col).lower() for keyword in ['日期', '时间', 'date', 'time']
        )]
        if not date_columns:
            validation_result['suggestions'].append("建议添加包含'日期'关键词的列名")
        
        # 检查是否有可识别的店铺名称列
        shop_columns = [col for col in df.columns if any(
            keyword in str(col).lower() for keyword in ['店铺', '商家', '门店', 'shop', 'store']
        )]
        if not shop_columns:
            validation_result['suggestions'].append("建议添加包含'店铺'关键词的列名")
        
        return validation_result
