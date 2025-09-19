"""
数据处理模块

负责数据清洗、匹配和统计分析，从原版本的大文件中提取核心数据处理逻辑。
"""

import pandas as pd
from typing import Dict, List, Optional, Callable
from utils.date_utils import DateUtils
from utils.file_utils import FileUtils


class DataProcessor:
    """数据处理器"""
    
    def __init__(self, progress_callback: Optional[Callable] = None, 
                 status_callback: Optional[Callable] = None):
        """
        初始化数据处理器
        
        Args:
            progress_callback: 进度回调函数
            status_callback: 状态回调函数
        """
        self.progress_callback = progress_callback
        self.status_callback = status_callback
    
    def update_progress(self, progress: int) -> None:
        """更新进度"""
        if self.progress_callback:
            self.progress_callback(progress)
    
    def update_status(self, message: str) -> None:
        """更新状态"""
        if self.status_callback:
            self.status_callback(message)
        print(message, flush=True)
    
    def identify_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        智能识别和重命名列
        
        Args:
            df: 输入数据框
            
        Returns:
            Dict[str, str]: 列名映射字典
        """
        column_mapping = {}
        columns = df.columns.tolist()
        
        self.update_status(f"开始识别列名，共{len(columns)}列: {columns}")
        
        # 尝试识别日期列
        date_keywords = ['日期', '时间', '日', 'date', 'time']
        for col in columns:
            col_str = str(col).strip().lower()
            if any(keyword in col_str for keyword in date_keywords):
                column_mapping[col] = '日期'
                self.update_status(f"识别到日期列: {col}")
                break
        
        # 尝试识别店铺名称列
        shop_keywords = ['店铺', '商家', '门店', '店名', '名称', 'shop', 'store', '商户']
        for col in columns:
            col_str = str(col).strip().lower()
            if any(keyword in col_str for keyword in shop_keywords):
                column_mapping[col] = '店铺名称'
                self.update_status(f"识别到店铺名称列: {col}")
                break
        
        # 如果没有找到日期列，使用第一列
        if '日期' not in column_mapping.values() and len(columns) > 0:
            column_mapping[columns[0]] = '日期'
            self.update_status(f"使用第一列作为日期列: {columns[0]}")
        
        # 如果没有找到店铺名称列，使用第二列
        if '店铺名称' not in column_mapping.values() and len(columns) > 1:
            column_mapping[columns[1]] = '店铺名称'
            self.update_status(f"使用第二列作为店铺名称列: {columns[1]}")
        
        return column_mapping
    
    def check_shop_owner(self, shop_name: str, shop_lists: Dict[str, List[str]]) -> str:
        """
        通过商家名称检查店铺属于哪个运营人员
        
        Args:
            shop_name: 店铺名称
            shop_lists: 各运营人员的店铺列表字典
            
        Returns:
            str: 运营人员名称或"其他"
        """
        if pd.isna(shop_name):
            return "未知"
        
        shop_str = str(shop_name).strip()
        
        for operator, shops in shop_lists.items():
            if shop_str in shops:
                return operator
        
        return "其他"
    
    def check_shop_owner_by_id(self, store_id, store_id_lists: Dict[str, List[str]]) -> str:
        """
        通过门店ID检查店铺属于哪个运营人员
        
        Args:
            store_id: 门店ID (可能是数值或字符串)
            store_id_lists: 各运营人员的门店ID列表字典
            
        Returns:
            str: 运营人员名称或"其他"
        """
        if pd.isna(store_id):
            return "未知"
        
        # 将门店ID转换为字符串进行比较
        store_id_str = str(int(float(store_id))).strip() if pd.notna(store_id) else ""
        
        for operator, store_ids in store_id_lists.items():
            # 将列表中的ID也转换为字符串进行比较
            id_strings = [str(id_val).strip() for id_val in store_ids]
            if store_id_str in id_strings:
                return operator
        
        return "其他"
    
    def load_store_id_lists(self, file_paths: Dict[str, str]) -> Dict[str, List[str]]:
        """
        加载各运营人员的门店ID列表
        
        Args:
            file_paths: 各运营人员门店ID文件路径字典
            
        Returns:
            Dict[str, List[str]]: 各运营人员的门店ID列表
        """
        from utils.file_utils import FileUtils
        
        store_id_lists = {}
        operators = ["杨有淇", "王郡江", "张玉莲", "彭润梅"]
        file_keys = ["yang_file", "wang_file", "zhang_file", "peng_file"]
        
        for operator, file_key in zip(operators, file_keys):
            if file_key in file_paths:
                try:
                    store_ids = FileUtils.read_text_file(file_paths[file_key])
                    # 过滤掉空行并转换为字符串
                    store_ids = [str(id_val).strip() for id_val in store_ids if str(id_val).strip()]
                    store_id_lists[operator] = store_ids
                    self.update_status(f"{operator}负责的门店ID数量: {len(store_ids)}")
                except Exception as e:
                    self.update_status(f"读取{operator}门店ID文件失败: {e}")
                    store_id_lists[operator] = []
            else:
                store_id_lists[operator] = []
        
        return store_id_lists
    
    def clean_and_prepare_data(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> pd.DataFrame:
        """
        清洗和预处理数据
        
        Args:
            df: 原始数据框
            column_mapping: 列名映射
            
        Returns:
            pd.DataFrame: 清洗后的数据框
        """
        # 重命名列
        if column_mapping:
            df = df.rename(columns=column_mapping)
        
        # 处理标准格式的代运营账单
        if '代运营账单' in df.columns:
            standard_mapping = {
                '代运营账单': '日期',
                'Unnamed: 1': '店铺名称',
                'Unnamed: 2': '门店ID',
                'Unnamed: 3': '结算周期',
                'Unnamed: 4': '费用类型',
                'Unnamed: 5': '结算金额',
                'Unnamed: 6': '扣费说明'
            }
            df = df.rename(columns=standard_mapping)
            self.update_status("已应用标准代运营账单列名")
        
        # 确保关键列存在
        if '日期' not in df.columns and len(df.columns) > 0:
            self.update_status("警告: 找不到'日期'列，将使用第一列作为日期列")
            df = df.rename(columns={df.columns[0]: '日期'})
        
        if '店铺名称' not in df.columns:
            self.update_status("警告: 找不到'店铺名称'列，将使用第二列作为店铺名称列")
            if len(df.columns) > 1:
                df = df.rename(columns={df.columns[1]: '店铺名称'})
            else:
                raise Exception("数据格式不符合要求，无法继续分析")
        
        # 转换日期列
        self.update_status("开始处理日期列...")
        df['日期'] = DateUtils.convert_to_datetime(df['日期'])
        
        return df
    
    def assign_operators(self, df: pd.DataFrame, shop_lists: Dict[str, List[str]], 
                        match_mode: str = "name", store_id_lists: Optional[Dict[str, List[str]]] = None) -> pd.DataFrame:
        """
        为数据分配运营人员
        
        Args:
            df: 数据框
            shop_lists: 各运营人员店铺列表 (用于名称匹配)
            match_mode: 匹配模式 ("name" 或 "id")
            store_id_lists: 各运营人员门店ID列表 (用于ID匹配)
            
        Returns:
            pd.DataFrame: 添加运营人员列的数据框
        """
        self.update_status(f"开始分配运营人员 (匹配模式: {'商家名称' if match_mode == 'name' else '门店ID'})...")
        
        if match_mode == "name":
            # 使用商家名称匹配
            if '店铺名称' not in df.columns:
                raise ValueError("数据中未找到'店铺名称'列，无法进行名称匹配")
            
            df['运营人员'] = df['店铺名称'].apply(
                lambda x: self.check_shop_owner(x, shop_lists)
            )
        else:  # match_mode == "id"
            # 使用门店ID匹配
            if '门店ID' not in df.columns:
                raise ValueError("数据中未找到'门店ID'列，无法进行ID匹配")
            
            if not store_id_lists:
                raise ValueError("门店ID匹配模式下必须提供store_id_lists")
            
            df['运营人员'] = df['门店ID'].apply(
                lambda x: self.check_shop_owner_by_id(x, store_id_lists)
            )
        
        # 显示匹配情况
        for operator in ["杨有淇", "王郡江", "张玉莲", "彭润梅", "其他"]:
            count = sum(df['运营人员'] == operator)
            self.update_status(f"{operator}匹配到的记录数: {count}")
        
        return df
    
    def calculate_basic_statistics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算基础统计数据
        
        Args:
            df: 数据框
            
        Returns:
            pd.DataFrame: 统计结果
        """
        self.update_status("计算基础统计数据...")
        
        # 统计每个运营人员的记录数和唯一店铺数
        operator_stats = df.groupby('运营人员').agg({
            '店铺名称': ['count', 'nunique']
        })
        operator_stats.columns = ['抽点记录数', '唯一店铺数']
        operator_stats = operator_stats.reset_index()
        
        return operator_stats
    
    def calculate_daily_statistics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算每日统计数据
        
        Args:
            df: 数据框
            
        Returns:
            pd.DataFrame: 每日统计结果
        """
        self.update_status("计算每日统计数据...")
        
        try:
            # 按日期和运营人员分组统计
            if pd.api.types.is_datetime64_any_dtype(df['日期']):
                # 使用日期的日期部分进行分组
                daily_stats = df.groupby([df['日期'].dt.date, '运营人员']).size().reset_index(name='抽点记录数')
                # 计算每天每个运营的唯一店铺数
                unique_shops = df.groupby([df['日期'].dt.date, '运营人员'])['店铺名称'].nunique().reset_index(name='唯一店铺数')
            else:
                # 直接使用原始日期分组
                daily_stats = df.groupby(['日期', '运营人员']).size().reset_index(name='抽点记录数')
                unique_shops = df.groupby(['日期', '运营人员'])['店铺名称'].nunique().reset_index(name='唯一店铺数')
            
            # 合并结果
            daily_stats = pd.merge(daily_stats, unique_shops, on=['日期', '运营人员'], how='outer')
            
            self.update_status("每日统计计算完成")
            return daily_stats
            
        except Exception as e:
            self.update_status(f"按日期分组统计失败: {e}")
            return pd.DataFrame()
    
    def detect_amount_columns(self, df: pd.DataFrame) -> Optional[str]:
        """
        检测金额相关的列
        
        Args:
            df: 数据框
            
        Returns:
            Optional[str]: 金额列名，如果没有找到返回None
        """
        priority_amount_columns = []
        amount_columns = []
        
        high_priority_keywords = [
            '金额', '结算金额', '抽点金额', '费用', '结算', '价格',
            '收费', '扣费', '抽点', '服务费', '佣金',
            'amount', 'fee', 'cost', 'price', 'charge'
        ]
        
        for col in df.columns:
            col_str = str(col).strip().lower()
            if any(keyword in col_str for keyword in high_priority_keywords):
                if 'id' not in col_str and '说明' not in col_str and '周期' not in col_str and '类型' not in col_str:
                    priority_amount_columns.append(col)
                else:
                    amount_columns.append(col)
        
        # 优先使用高优先级金额列
        final_amount_columns = priority_amount_columns if priority_amount_columns else amount_columns
        
        if final_amount_columns:
            amount_col = final_amount_columns[0]
            self.update_status(f"识别到金额列 '{amount_col}'")
            return amount_col
        else:
            self.update_status("未找到可用的金额列")
            return None
