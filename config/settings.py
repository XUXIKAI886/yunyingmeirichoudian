"""
系统配置文件

重构版本的统一配置管理，便于维护和扩展。
"""

import os
from typing import Dict, List

# 应用基本信息
APP_NAME = "运营每日抽点店铺统计系统"
APP_VERSION = "2.0.0"
APP_AUTHOR = "xuxikai886" 
APP_EMAIL = "xuxikai886@gmail.com"

# 文件路径配置
class PathConfig:
    """路径配置类"""
    
    # 基础目录
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    SRC_DIR = os.path.join(BASE_DIR, "src")
    DATA_DIR = os.path.join(BASE_DIR, "data")
    DOCS_DIR = os.path.join(BASE_DIR, "docs")
    TESTS_DIR = os.path.join(BASE_DIR, "tests")
    
    # 数据目录
    INPUT_DIR = os.path.join(DATA_DIR, "input")
    OUTPUT_DIR = os.path.join(DATA_DIR, "output")
    
    # 默认文件名
    DEFAULT_OUTPUT_DIR = "output"
    
    @classmethod
    def ensure_dirs(cls):
        """确保所有必要目录存在"""
        dirs = [
            cls.DATA_DIR, cls.INPUT_DIR, cls.OUTPUT_DIR,
            cls.DOCS_DIR, cls.TESTS_DIR
        ]
        
        for dir_path in dirs:
            os.makedirs(dir_path, exist_ok=True)

# GUI配置
class GUIConfig:
    """GUI配置类"""
    
    # 窗口设置
    WINDOW_TITLE = f"{APP_NAME} - 重构版 v{APP_VERSION}"
    WINDOW_SIZE = "900x750"
    MIN_WINDOW_SIZE = (800, 600)
    
    # 主题设置
    PREFERRED_THEMES = ['clam', 'vista', 'xpnative', 'winnative']
    
    # 字体设置
    DEFAULT_FONT = ('Arial', 9)
    TITLE_FONT = ('Arial', 16, 'bold')
    CODE_FONT = ('Consolas', 9)
    
    # 颜色设置
    COLORS = {
        'background': '#f0f0f0',
        'success': 'green',
        'warning': 'orange', 
        'error': 'red',
        'info': 'blue'
    }

# 数据处理配置
class DataConfig:
    """数据处理配置类"""
    
    # 支持的文件编码
    SUPPORTED_ENCODINGS = ['utf-8', 'gbk', 'gb2312', 'cp936']
    
    # 支持的Excel格式
    EXCEL_EXTENSIONS = ['.xlsx', '.xls']
    
    # 文本文件扩展名
    TEXT_EXTENSIONS = ['.txt']
    
    # 列名识别关键词
    DATE_KEYWORDS = ['日期', '时间', '日', 'date', 'time']
    SHOP_KEYWORDS = ['店铺', '商家', '门店', '店名', '名称', 'shop', 'store', '商户']
    AMOUNT_KEYWORDS = [
        '金额', '结算金额', '抽点金额', '费用', '结算', '价格',
        '收费', '扣费', '抽点', '服务费', '佣金',
        'amount', 'fee', 'cost', 'price', 'charge'
    ]
    
    # 运营人员列表
    OPERATORS = ['杨有淇', '王郡江', '张玉莲', '彭润梅']
    
    # 默认输出文件名
    OUTPUT_FILES = {
        'basic_stats': '运营人员抽点统计.xlsx',
        'daily_stats': '运营人员每日抽点统计.xlsx',
        'amount_stats': '运营人员每日抽点金额统计.xlsx',
        'comparison_chart': '运营人员抽点记录数对比.png',
        'shop_count_chart': '运营人员负责店铺数量对比.png',
        'trend_chart': '运营人员每日抽点店铺数趋势.png',
        'amount_trend_chart': '运营人员每日抽点金额趋势.png'
    }

# 图表配置
class ChartConfig:
    """图表配置类"""
    
    # 图表尺寸
    FIGURE_SIZE = (12, 6)
    SMALL_FIGURE_SIZE = (10, 6)
    
    # DPI设置
    DPI = 300
    
    # 颜色配置
    OPERATOR_COLORS = {
        '杨有淇': 'blue',
        '王郡江': 'orange', 
        '张玉莲': 'green',
        '彭润梅': 'red'
    }
    
    # 字体配置
    FONT_FAMILY = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS']
    
    # 图表样式
    STYLE_CONFIG = {
        'grid': True,
        'grid_alpha': 0.3,
        'line_width': 2,
        'marker_size': 6
    }

# 日志配置
class LogConfig:
    """日志配置类"""
    
    # 日志级别
    LOG_LEVEL = "INFO"
    
    # 日志格式
    LOG_FORMAT = "[%(asctime)s] %(levelname)s: %(message)s"
    
    # 日志文件路径
    LOG_FILE = os.path.join(PathConfig.BASE_DIR, "application.log")

# 性能配置
class PerformanceConfig:
    """性能配置类"""
    
    # 大数据阈值（行数）
    LARGE_DATA_THRESHOLD = 10000
    
    # 批处理大小
    BATCH_SIZE = 1000
    
    # 内存使用限制（MB）
    MEMORY_LIMIT = 512

# 验证配置
class ValidationConfig:
    """数据验证配置类"""
    
    # 最小数据行数
    MIN_DATA_ROWS = 1
    
    # 最小列数
    MIN_COLUMNS = 2
    
    # 日期列有效率阈值
    DATE_VALIDITY_THRESHOLD = 0.8
    
    # 店铺名称最大长度
    MAX_SHOP_NAME_LENGTH = 200

def get_config_summary() -> Dict[str, any]:
    """获取配置摘要"""
    return {
        'app_name': APP_NAME,
        'app_version': APP_VERSION,
        'base_dir': PathConfig.BASE_DIR,
        'supported_operators': DataConfig.OPERATORS,
        'chart_colors': ChartConfig.OPERATOR_COLORS,
        'window_size': GUIConfig.WINDOW_SIZE
    }

def validate_config() -> bool:
    """验证配置有效性"""
    try:
        # 确保必要目录存在
        PathConfig.ensure_dirs()
        
        # 验证运营人员列表不为空
        if not DataConfig.OPERATORS:
            return False
        
        # 验证颜色配置完整性
        for operator in DataConfig.OPERATORS:
            if operator not in ChartConfig.OPERATOR_COLORS:
                return False
        
        return True
    except Exception:
        return False

# 初始化配置
if __name__ == "__main__":
    # 验证配置
    if validate_config():
        print("✅ 配置验证通过")
        print(f"📁 基础目录: {PathConfig.BASE_DIR}")
        print(f"🎨 支持的运营人员: {', '.join(DataConfig.OPERATORS)}")
    else:
        print("❌ 配置验证失败")
