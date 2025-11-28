# 配置文件

import os
from datetime import datetime

# 项目根目录
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 数据路径
DATA_DIR = os.path.join(ROOT_DIR, 'data')
WATCHLIST_PATH = os.path.join(DATA_DIR, 'watchlist.csv')
FEEDBACK_PATH = os.path.join(DATA_DIR, 'feedback.csv')

# 输出路径
OUTPUT_DIR = os.path.join(ROOT_DIR, 'output')

# 模型路径
MODEL_DIR = os.path.join(ROOT_DIR, 'model')
MODEL_PATH = os.path.join(MODEL_DIR, 'lgb_model.txt')

# 特征计算配置
TRADE_TIME = {  # 交易时间配置
    'open': '09:30',
    'close': '15:00',
    'analysis_cutoff': '14:30',
    'last_30min_start': '14:30',
    'last_15min_start': '14:45'
}

# 模型训练配置
TRAIN_DAYS = 180  # 初始训练数据天数
MIN_SAMPLES = 1000  # 最小训练样本数
INCREMENTAL_TRAIN_INTERVAL = 7  # 增量训练间隔（天）

# 风控配置
RISK_RULES = {
    'safe': {
        'up_ratio_threshold': 0.6,  # 上涨家数占比 > 60%
        'limit_down_threshold': 10,  # 跌停家数 < 10
        'recommend_threshold': 0.7  # 推荐概率 ≥ 70%
    },
    'cautious': {
        'shanghai_drop_threshold': 1.0,  # 上证跌 > 1%
        'limit_down_threshold': 15,  # 跌停家数 ≥ 15
        'recommend_threshold': 0.75,  # 推荐概率 ≥ 75%
        'bias20_threshold': 8.0  # 排除BIAS20 > 8%的高位股
    },
    'pause': {
        'system_risk_conditions': [
            'shanghai_drop > 3%',
            'limit_down > 50'
        ]
    }
}

# 特征配置
FEATURES = {
    'volume_features': ['last_30min_volume_ratio', 'last_15min_slope'],
    'tech_features': ['rsi6', 'above_ma5', 'bias20'],
    'fund_features': ['main_net_flow_ratio', 'volume_ratio'],
    'sentiment_features': ['news_score'],
    'market_features': ['market_up_ratio', 'zt_continue_return']
}

# 舆情关键词
POSITIVE_KEYWORDS = [
    '业绩预增', '签订订单', '政策支持', '利好', '增长',
    '盈利', '超预期', '创新高', '战略合作', '收购',
    '重组', '增持', '回购', '分红', '举牌'
]

# 其他配置
TARGET_RETURN = 1.0  # 目标涨幅（%）
MIN_PROBABILITY = 0.5  # 最低预测概率
STOP_LOSS_RATIO = 2.0  # 止损比例（%）
BUY_INTERVAL = 0.5  # 买入区间（%）

# 日期处理

def get_current_date():
    """获取当前日期，格式：YYYYMMDD"""
    return datetime.now().strftime('%Y%m%d')


def get_formatted_date(date_str):
    """将日期格式化为YYYY-MM-DD"""
    return datetime.strptime(date_str, '%Y%m%d').strftime('%Y-%m-%d')


def is_valid_date(date_str, allow_future=False):
    """检查日期是否有效
    
    Args:
        date_str: 日期字符串，格式YYYYMMDD
        allow_future: 是否允许未来日期，默认为False
        
    Returns:
        bool: 日期是否有效
    """
    try:
        date = datetime.strptime(date_str, '%Y%m%d')
        if not allow_future:
            current_date = datetime.now()
            return date <= current_date
        return True
    except ValueError:
        return False

# 确保目录存在
def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)

# 初始化必要的目录
ensure_dir(DATA_DIR)
ensure_dir(OUTPUT_DIR)
ensure_dir(MODEL_DIR)