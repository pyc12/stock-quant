"""
工具函数
"""
from datetime import datetime, date
from typing import Optional
import re


def is_trading_time(dt: datetime = None) -> bool:
    """
    判断是否在交易时间内
    
    交易时间：
    - 上午：9:30 - 11:30
    - 下午：13:00 - 15:00
    """
    if dt is None:
        dt = datetime.now()
    
    # 周末不交易
    if dt.weekday() >= 5:
        return False
    
    current_time = dt.time()
    
    # 上午交易时间
    from datetime import time
    morning_start = time(9, 30)
    morning_end = time(11, 30)
    
    # 下午交易时间
    afternoon_start = time(13, 0)
    afternoon_end = time(15, 0)
    
    if morning_start <= current_time <= morning_end:
        return True
    if afternoon_start <= current_time <= afternoon_end:
        return True
    
    return False


def format_stock_code(code: str) -> str:
    """格式化股票代码（补全6位）"""
    if not code:
        return code
    code = code.strip()
    # 去除前缀
    code = re.sub(r'^(sh|sz|SH|SZ)', '', code)
    # 补全6位
    return code.zfill(6)


def get_market_code(code: str) -> str:
    """
    获取市场代码
    
    上海证券交易所：600xxx, 601xxx, 603xxx, 688xxx
    深圳证券交易所：000xxx, 001xxx, 002xxx, 003xxx, 300xxx
    """
    code = format_stock_code(code)
    
    if code.startswith(('60', '68')):
        return f"sh{code}"
    elif code.startswith(('00', '30')):
        return f"sz{code}"
    else:
        return code


def calculate_change_pct(current: float, previous: float) -> float:
    """计算涨跌幅"""
    if previous == 0:
        return 0
    return round((current - previous) / previous * 100, 2)


def format_number(num: float, decimal: int = 2) -> str:
    """格式化数字（添加单位）"""
    if abs(num) >= 1e8:
        return f"{num / 1e8:.{decimal}f}亿"
    elif abs(num) >= 1e4:
        return f"{num / 1e4:.{decimal}f}万"
    else:
        return f"{num:.{decimal}f}"


def format_volume(volume: int) -> str:
    """格式化成交量"""
    if volume >= 1e8:
        return f"{volume / 1e8:.2f}亿手"
    elif volume >= 1e4:
        return f"{volume / 1e4:.2f}万手"
    else:
        return f"{volume}手"


def get_stock_color(change_pct: float) -> str:
    """
    根据涨跌幅获取颜色（A股习惯）
    
    涨：红色
    跌：绿色
    平：灰色
    """
    if change_pct > 0:
        return "red"
    elif change_pct < 0:
        return "green"
    else:
        return "gray"
