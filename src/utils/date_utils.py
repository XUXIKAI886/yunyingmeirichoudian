"""
日期处理工具函数

统一处理日期相关的操作，解决原版本中日期处理逻辑分散的问题。
"""

import pandas as pd
from datetime import datetime
from typing import Optional


class DateUtils:
    """日期处理工具类"""
    
    @staticmethod
    def convert_to_datetime(date_series: pd.Series) -> pd.Series:
        """
        将日期列转换为日期类型
        
        Args:
            date_series: 日期列
            
        Returns:
            pd.Series: 转换后的日期列
        """
        try:
            # 如果已经是日期类型，直接返回
            if pd.api.types.is_datetime64_any_dtype(date_series):
                return date_series
            
            # 尝试转换为日期类型
            converted = pd.to_datetime(date_series, errors='coerce')
            
            # 检查转换结果
            nat_count = converted.isna().sum()
            if nat_count > 0:
                print(f"警告: 日期转换后有{nat_count}个无效日期")
            
            return converted
            
        except Exception as e:
            print(f"日期转换失败: {e}")
            return date_series
    
    @staticmethod
    def format_date_for_display(date_obj) -> str:
        """
        格式化日期用于显示
        
        Args:
            date_obj: 日期对象
            
        Returns:
            str: 格式化后的日期字符串
        """
        if pd.isna(date_obj):
            return ""
        
        if isinstance(date_obj, str):
            return date_obj
        
        try:
            if hasattr(date_obj, 'strftime'):
                return date_obj.strftime('%Y-%m-%d')
            else:
                return str(date_obj)
        except:
            return str(date_obj)
    
    @staticmethod
    def get_date_range_info(date_series: pd.Series) -> dict:
        """
        获取日期范围信息
        
        Args:
            date_series: 日期列
            
        Returns:
            dict: 日期范围信息
        """
        if date_series.empty:
            return {
                'start_date': None,
                'end_date': None,
                'date_count': 0,
                'date_range_days': 0
            }
        
        # 转换为日期类型
        date_series_clean = DateUtils.convert_to_datetime(date_series).dropna()
        
        if date_series_clean.empty:
            return {
                'start_date': None,
                'end_date': None,
                'date_count': 0,
                'date_range_days': 0
            }
        
        start_date = date_series_clean.min()
        end_date = date_series_clean.max()
        date_count = len(date_series_clean.unique())
        
        try:
            date_range_days = (end_date - start_date).days + 1
        except:
            date_range_days = 0
        
        return {
            'start_date': start_date,
            'end_date': end_date,
            'date_count': date_count,
            'date_range_days': date_range_days
        }
    
    @staticmethod
    def group_by_date(df: pd.DataFrame, date_column: str) -> pd.DataFrame:
        """
        按日期分组
        
        Args:
            df: 数据框
            date_column: 日期列名
            
        Returns:
            pd.DataFrame: 按日期分组后的数据
        """
        # 确保日期列是日期类型
        df = df.copy()
        df[date_column] = DateUtils.convert_to_datetime(df[date_column])
        
        # 按日期的日期部分进行分组
        if pd.api.types.is_datetime64_any_dtype(df[date_column]):
            df['_date_only'] = df[date_column].dt.date
            return df
        else:
            df['_date_only'] = df[date_column]
            return df
    
    @staticmethod
    def validate_date_column(df: pd.DataFrame, date_column: str) -> bool:
        """
        验证日期列的有效性
        
        Args:
            df: 数据框
            date_column: 日期列名
            
        Returns:
            bool: 是否为有效的日期列
        """
        if date_column not in df.columns:
            return False
        
        date_series = df[date_column].dropna()
        if date_series.empty:
            return False
        
        # 尝试转换为日期类型
        try:
            converted = pd.to_datetime(date_series, errors='coerce')
            valid_count = converted.notna().sum()
            total_count = len(date_series)
            
            # 如果超过80%的数据能成功转换为日期，认为是有效的日期列
            return (valid_count / total_count) > 0.8
        except:
            return False
