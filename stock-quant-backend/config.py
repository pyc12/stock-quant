"""
配置文件
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent

# 数据库配置
DATABASE_URL = f"sqlite:///{BASE_DIR}/data/stock_quant.db"

# 数据采集配置
DATA_UPDATE_INTERVAL = 60  # 实时数据更新间隔（秒）
DAILY_UPDATE_TIME = "15:30"  # 日线数据更新时间

# 选股推荐配置
RECOMMENDATION_TOP_N = 10  # 推荐股票数量

# 技术指标参数
MA_PERIODS = [5, 10, 20, 60]  # 均线周期
RSI_PERIOD = 14  # RSI 周期
MACD_FAST = 12  # MACD 快线
MACD_SLOW = 26  # MACD 慢线
MACD_SIGNAL = 9  # MACD 信号线
KDJ_N = 9  # KDJ 周期
BOLL_PERIOD = 20  # 布林带周期
BOLL_STD = 2  # 布林带标准差

# 通知配置
NOTIFY_ENABLED = os.getenv("NOTIFY_ENABLED", "false").lower() == "true"
DINGTALK_WEBHOOK = os.getenv("DINGTALK_WEBHOOK", "")
WECOM_WEBHOOK = os.getenv("WECOM_WEBHOOK", "")
SERVERCHAN_KEY = os.getenv("SERVERCHAN_KEY", "")

# API 配置
API_PREFIX = "/api"
CORS_ORIGINS = ["*"]
