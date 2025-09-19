"""
文件处理工具函数

解决原版本中文件处理代码分散的问题，统一管理文件操作。
"""

import os
import pandas as pd
from typing import List, Optional


class FileUtils:
    """文件处理工具类"""
    
    @staticmethod
    def read_text_file(filepath: str) -> List[str]:
        """
        读取文本文件，支持多种编码
        
        Args:
            filepath: 文件路径
            
        Returns:
            List[str]: 文件行内容列表
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        # 尝试不同的编码方式读取文件
        encodings = ['utf-8', 'gbk', 'gb2312', 'cp936']
        
        for encoding in encodings:
            try:
                with open(filepath, 'r', encoding=encoding) as f:
                    lines = [line.strip() for line in f.readlines() if line.strip()]
                return lines
            except UnicodeDecodeError:
                continue
        
        raise ValueError(f"无法使用已知编码读取文件: {filepath}")
    
    @staticmethod
    def read_shop_list(filepath: str) -> List[str]:
        """
        读取店铺列表文件
        
        Args:
            filepath: 店铺列表文件路径
            
        Returns:
            List[str]: 店铺名称列表
        """
        try:
            return FileUtils.read_text_file(filepath)
        except Exception as e:
            print(f"读取店铺文件失败 {filepath}: {e}")
            return []
    
    @staticmethod
    def read_excel_file(filepath: str) -> pd.DataFrame:
        """
        读取Excel文件，智能处理格式
        
        Args:
            filepath: Excel文件路径
            
        Returns:
            pd.DataFrame: Excel数据
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Excel文件不存在: {filepath}")
        
        try:
            # 先读取前几行检查格式
            df_check = pd.read_excel(filepath, nrows=3)
            
            # 检查第一行是否为标题行
            first_row_is_header = False
            if '日期' in str(df_check.iloc[0].values) or '商家名称' in str(df_check.iloc[0].values):
                first_row_is_header = True
            
            # 根据检测结果读取完整数据
            if first_row_is_header:
                df = pd.read_excel(filepath, skiprows=1)
            else:
                df = pd.read_excel(filepath)
            
            return df
            
        except Exception as e:
            # 尝试使用xlrd引擎读取
            try:
                df = pd.read_excel(filepath, engine='xlrd')
                return df
            except Exception as e2:
                raise Exception(f"无法读取Excel文件 {filepath}: {e2}")
    
    @staticmethod
    def ensure_output_dir(output_dir: str) -> str:
        """
        确保输出目录存在
        
        Args:
            output_dir: 输出目录路径
            
        Returns:
            str: 输出目录路径
        """
        os.makedirs(output_dir, exist_ok=True)
        return output_dir
    
    @staticmethod
    def save_dataframe_to_excel(df: pd.DataFrame, filepath: str) -> None:
        """
        保存DataFrame到Excel文件
        
        Args:
            df: 要保存的DataFrame
            filepath: 保存路径
        """
        df.to_excel(filepath, index=False)
    
    @staticmethod
    def get_file_size_mb(filepath: str) -> float:
        """
        获取文件大小（MB）
        
        Args:
            filepath: 文件路径
            
        Returns:
            float: 文件大小（MB）
        """
        if os.path.exists(filepath):
            size_bytes = os.path.getsize(filepath)
            return size_bytes / (1024 * 1024)
        return 0.0
