"""
技术指标计算服务
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import MA_PERIODS, RSI_PERIOD, MACD_FAST, MACD_SLOW, MACD_SIGNAL, KDJ_N, BOLL_PERIOD, BOLL_STD


class TechnicalIndicators:
    """技术指标计算器"""
    
    @staticmethod
    def calculate_ma(df: pd.DataFrame, periods: List[int] = None) -> pd.DataFrame:
        """
        计算移动平均线 MA
        
        Args:
            df: 包含 close 列的 DataFrame
            periods: 周期列表，如 [5, 10, 20, 60]
        
        Returns:
            添加了 MA 列的 DataFrame
        """
        if periods is None:
            periods = MA_PERIODS
        
        df = df.copy()
        for period in periods:
            df[f"ma{period}"] = df["close"].rolling(window=period).mean()
        
        return df
    
    @staticmethod
    def calculate_ema(df: pd.DataFrame, period: int) -> pd.Series:
        """计算指数移动平均线 EMA"""
        return df["close"].ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_macd(df: pd.DataFrame, fast: int = None, slow: int = None, 
                       signal: int = None) -> pd.DataFrame:
        """
        计算 MACD 指标
        
        Args:
            df: 包含 close 列的 DataFrame
            fast: 快线周期
            slow: 慢线周期
            signal: 信号线周期
        
        Returns:
            添加了 macd, macd_signal, macd_hist 列的 DataFrame
        """
        fast = fast or MACD_FAST
        slow = slow or MACD_SLOW
        signal = signal or MACD_SIGNAL
        
        df = df.copy()
        
        # 计算 EMA
        ema_fast = df["close"].ewm(span=fast, adjust=False).mean()
        ema_slow = df["close"].ewm(span=slow, adjust=False).mean()
        
        # MACD 线 = 快线 EMA - 慢线 EMA
        df["macd"] = ema_fast - ema_slow
        
        # 信号线 = MACD 的 EMA
        df["macd_signal"] = df["macd"].ewm(span=signal, adjust=False).mean()
        
        # MACD 柱状图 = MACD - 信号线
        df["macd_hist"] = df["macd"] - df["macd_signal"]
        
        return df
    
    @staticmethod
    def calculate_rsi(df: pd.DataFrame, period: int = None) -> pd.DataFrame:
        """
        计算 RSI 指标
        
        Args:
            df: 包含 close 列的 DataFrame
            period: RSI 周期
        
        Returns:
            添加了 rsi 列的 DataFrame
        """
        period = period or RSI_PERIOD
        
        df = df.copy()
        
        # 计算价格变化
        delta = df["close"].diff()
        
        # 分离上涨和下跌
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        
        # 计算平均上涨和下跌
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()
        
        # 计算 RS 和 RSI
        rs = avg_gain / avg_loss
        df["rsi"] = 100 - (100 / (1 + rs))
        
        return df
    
    @staticmethod
    def calculate_kdj(df: pd.DataFrame, n: int = None) -> pd.DataFrame:
        """
        计算 KDJ 指标
        
        Args:
            df: 包含 high, low, close 列的 DataFrame
            n: KDJ 周期
        
        Returns:
            添加了 k, d, j 列的 DataFrame
        """
        n = n or KDJ_N
        
        df = df.copy()
        
        # 计算 RSV
        low_n = df["low"].rolling(window=n).min()
        high_n = df["high"].rolling(window=n).max()
        rsv = (df["close"] - low_n) / (high_n - low_n) * 100
        
        # 计算 K, D, J
        df["k"] = rsv.ewm(com=2, adjust=False).mean()
        df["d"] = df["k"].ewm(com=2, adjust=False).mean()
        df["j"] = 3 * df["k"] - 2 * df["d"]
        
        return df
    
    @staticmethod
    def calculate_boll(df: pd.DataFrame, period: int = None, std_dev: int = None) -> pd.DataFrame:
        """
        计算布林带指标
        
        Args:
            df: 包含 close 列的 DataFrame
            period: 周期
            std_dev: 标准差倍数
        
        Returns:
            添加了 boll_upper, boll_mid, boll_lower 列的 DataFrame
        """
        period = period or BOLL_PERIOD
        std_dev = std_dev or BOLL_STD
        
        df = df.copy()
        
        # 中轨 = N 日移动平均
        df["boll_mid"] = df["close"].rolling(window=period).mean()
        
        # 标准差
        std = df["close"].rolling(window=period).std()
        
        # 上轨 = 中轨 + K * 标准差
        df["boll_upper"] = df["boll_mid"] + std_dev * std
        
        # 下轨 = 中轨 - K * 标准差
        df["boll_lower"] = df["boll_mid"] - std_dev * std
        
        return df
    
    @staticmethod
    def calculate_volume_ma(df: pd.DataFrame, periods: List[int] = [5, 10]) -> pd.DataFrame:
        """计算成交量均线"""
        df = df.copy()
        for period in periods:
            df[f"volume_ma{period}"] = df["volume"].rolling(window=period).mean()
        return df
    
    @staticmethod
    def calculate_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        计算所有技术指标
        
        Args:
            df: 包含 OHLCV 数据的 DataFrame
        
        Returns:
            添加了所有技术指标的 DataFrame
        """
        if df.empty:
            return df
        
        df = TechnicalIndicators.calculate_ma(df)
        df = TechnicalIndicators.calculate_macd(df)
        df = TechnicalIndicators.calculate_rsi(df)
        df = TechnicalIndicators.calculate_kdj(df)
        df = TechnicalIndicators.calculate_boll(df)
        df = TechnicalIndicators.calculate_volume_ma(df)
        
        return df
    
    @staticmethod
    def get_latest_indicators(df: pd.DataFrame) -> Dict:
        """
        获取最新的技术指标值
        
        Args:
            df: 包含所有技术指标的 DataFrame
        
        Returns:
            Dict 最新的技术指标值
        """
        if df.empty:
            return {}
        
        latest = df.iloc[-1]
        
        indicators = {
            "close": latest.get("close"),
            "volume": latest.get("volume"),
            # MA
            "ma5": latest.get("ma5"),
            "ma10": latest.get("ma10"),
            "ma20": latest.get("ma20"),
            "ma60": latest.get("ma60"),
            # MACD
            "macd": latest.get("macd"),
            "macd_signal": latest.get("macd_signal"),
            "macd_hist": latest.get("macd_hist"),
            # RSI
            "rsi": latest.get("rsi"),
            # KDJ
            "k": latest.get("k"),
            "d": latest.get("d"),
            "j": latest.get("j"),
            # BOLL
            "boll_upper": latest.get("boll_upper"),
            "boll_mid": latest.get("boll_mid"),
            "boll_lower": latest.get("boll_lower"),
            # 成交量均线
            "volume_ma5": latest.get("volume_ma5"),
            "volume_ma10": latest.get("volume_ma10"),
        }
        
        # 移除 NaN 值
        return {k: v for k, v in indicators.items() if pd.notna(v)}


# 便捷函数
def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """计算所有技术指标"""
    return TechnicalIndicators.calculate_all_indicators(df)


def get_latest_indicators(df: pd.DataFrame) -> Dict:
    """获取最新技术指标"""
    return TechnicalIndicators.get_latest_indicators(df)
