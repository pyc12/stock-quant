"""
买卖信号生成服务
"""
import pandas as pd
import numpy as np
from datetime import datetime, date
from typing import List, Dict, Optional
import logging

from app.services.data_collector import DataCollector
from app.services.technical_indicators import TechnicalIndicators

logger = logging.getLogger(__name__)


class SignalGenerator:
    """信号生成器"""
    
    def __init__(self):
        self.data_collector = DataCollector()
    
    def check_ma_signal(self, df: pd.DataFrame) -> Optional[Dict]:
        """
        检查均线信号
        
        买入信号：
        - MA5 上穿 MA10（金叉）
        - MA5 上穿 MA20
        
        卖出信号：
        - MA5 下穿 MA10（死叉）
        - MA5 下穿 MA20
        """
        if df.empty or len(df) < 20:
            return None
        
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 当前均线值
        ma5 = latest.get("ma5", 0)
        ma10 = latest.get("ma10", 0)
        ma20 = latest.get("ma20", 0)
        
        # 前一日均线值
        prev_ma5 = prev.get("ma5", 0)
        prev_ma10 = prev.get("ma10", 0)
        prev_ma20 = prev.get("ma20", 0)
        
        # MA5 上穿 MA10（金叉）
        if prev_ma5 <= prev_ma10 and ma5 > ma10:
            return {
                "signal_type": "buy",
                "strategy": "MA金叉",
                "reason": f"MA5({ma5:.2f})上穿MA10({ma10:.2f})，短期趋势转强"
            }
        
        # MA5 上穿 MA20
        if prev_ma5 <= prev_ma20 and ma5 > ma20:
            return {
                "signal_type": "buy",
                "strategy": "MA金叉",
                "reason": f"MA5({ma5:.2f})上穿MA20({ma20:.2f})，中期趋势转强"
            }
        
        # MA5 下穿 MA10（死叉）
        if prev_ma5 >= prev_ma10 and ma5 < ma10:
            return {
                "signal_type": "sell",
                "strategy": "MA死叉",
                "reason": f"MA5({ma5:.2f})下穿MA10({ma10:.2f})，短期趋势转弱"
            }
        
        # MA5 下穿 MA20
        if prev_ma5 >= prev_ma20 and ma5 < ma20:
            return {
                "signal_type": "sell",
                "strategy": "MA死叉",
                "reason": f"MA5({ma5:.2f})下穿MA20({ma20:.2f})，中期趋势转弱"
            }
        
        return None
    
    def check_macd_signal(self, df: pd.DataFrame) -> Optional[Dict]:
        """
        检查 MACD 信号
        
        买入信号：
        - MACD 上穿信号线（金叉）
        - MACD 在零轴下方金叉（更强）
        
        卖出信号：
        - MACD 下穿信号线（死叉）
        """
        if df.empty or len(df) < 35:
            return None
        
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        macd = latest.get("macd", 0)
        macd_signal = latest.get("macd_signal", 0)
        macd_hist = latest.get("macd_hist", 0)
        
        prev_macd_hist = prev.get("macd_hist", 0)
        
        # MACD 金叉
        if prev_macd_hist <= 0 and macd_hist > 0:
            if macd < 0:  # 零轴下方金叉，更强
                return {
                    "signal_type": "buy",
                    "strategy": "MACD金叉",
                    "reason": f"MACD在零轴下方金叉，底部反转信号较强"
                }
            else:
                return {
                    "signal_type": "buy",
                    "strategy": "MACD金叉",
                    "reason": f"MACD金叉，趋势转强"
                }
        
        # MACD 死叉
        if prev_macd_hist >= 0 and macd_hist < 0:
            if macd > 0:  # 零轴上方死叉
                return {
                    "signal_type": "sell",
                    "strategy": "MACD死叉",
                    "reason": f"MACD在零轴上方死叉，顶部反转信号"
                }
            else:
                return {
                    "signal_type": "sell",
                    "strategy": "MACD死叉",
                    "reason": f"MACD死叉，趋势转弱"
                }
        
        return None
    
    def check_rsi_signal(self, df: pd.DataFrame) -> Optional[Dict]:
        """
        检查 RSI 信号
        
        买入信号：
        - RSI 从超卖区回升（RSI < 30 后回升）
        
        卖出信号：
        - RSI 进入超买区（RSI > 70）
        """
        if df.empty or len(df) < 15:
            return None
        
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        rsi = latest.get("rsi", 50)
        prev_rsi = prev.get("rsi", 50)
        
        # RSI 从超卖区回升
        if prev_rsi <= 30 and rsi > 30:
            return {
                "signal_type": "buy",
                "strategy": "RSI超卖反弹",
                "reason": f"RSI从超卖区({prev_rsi:.2f})回升至{rsi:.2f}，反弹信号"
            }
        
        # RSI 进入超买区
        if rsi > 70:
            return {
                "signal_type": "sell",
                "strategy": "RSI超买",
                "reason": f"RSI达到{rsi:.2f}，进入超买区，注意回调风险"
            }
        
        return None
    
    def check_kdj_signal(self, df: pd.DataFrame) -> Optional[Dict]:
        """
        检查 KDJ 信号
        
        买入信号：
        - K 上穿 D（金叉）
        - J < 20（超卖）
        
        卖出信号：
        - K 下穿 D（死叉）
        - J > 100（超买）
        """
        if df.empty or len(df) < 10:
            return None
        
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        k = latest.get("k", 50)
        d = latest.get("d", 50)
        j = latest.get("j", 50)
        
        prev_k = prev.get("k", 50)
        prev_d = prev.get("d", 50)
        
        # KDJ 金叉
        if prev_k <= prev_d and k > d:
            if j < 50:  # 低位金叉
                return {
                    "signal_type": "buy",
                    "strategy": "KDJ金叉",
                    "reason": f"KDJ在低位金叉(J={j:.2f})，买入信号较强"
                }
            else:
                return {
                    "signal_type": "buy",
                    "strategy": "KDJ金叉",
                    "reason": f"KDJ金叉，短期转强"
                }
        
        # J 值超卖
        if j < 20:
            return {
                "signal_type": "buy",
                "strategy": "KDJ超卖",
                "reason": f"J值仅为{j:.2f}，严重超卖，关注反弹机会"
            }
        
        # KDJ 死叉
        if prev_k >= prev_d and k < d:
            if j > 80:  # 高位死叉
                return {
                    "signal_type": "sell",
                    "strategy": "KDJ死叉",
                    "reason": f"KDJ在高位死叉(J={j:.2f})，卖出信号较强"
                }
            else:
                return {
                    "signal_type": "sell",
                    "strategy": "KDJ死叉",
                    "reason": f"KDJ死叉，短期转弱"
                }
        
        # J 值超买
        if j > 100:
            return {
                "signal_type": "sell",
                "strategy": "KDJ超买",
                "reason": f"J值达到{j:.2f}，严重超买，注意风险"
            }
        
        return None
    
    def check_boll_signal(self, df: pd.DataFrame) -> Optional[Dict]:
        """
        检查布林带信号
        
        买入信号：
        - 价格触及下轨
        
        卖出信号：
        - 价格触及上轨
        """
        if df.empty or len(df) < 20:
            return None
        
        latest = df.iloc[-1]
        
        close = latest.get("close", 0)
        boll_upper = latest.get("boll_upper", 0)
        boll_mid = latest.get("boll_mid", 0)
        boll_lower = latest.get("boll_lower", 0)
        
        # 价格触及下轨
        if close <= boll_lower * 1.01:  # 允许 1% 误差
            return {
                "signal_type": "buy",
                "strategy": "布林带下轨",
                "reason": f"价格触及布林带下轨({boll_lower:.2f})，关注反弹机会"
            }
        
        # 价格触及上轨
        if close >= boll_upper * 0.99:  # 允许 1% 误差
            return {
                "signal_type": "sell",
                "strategy": "布林带上轨",
                "reason": f"价格触及布林带上轨({boll_upper:.2f})，注意回调风险"
            }
        
        return None
    
    def generate_signals(self, code: str, name: str) -> List[Dict]:
        """
        生成股票的所有信号
        
        Args:
            code: 股票代码
            name: 股票名称
        
        Returns:
            List[Dict] 信号列表
        """
        signals = []
        
        try:
            # 获取历史数据
            df = self.data_collector.get_stock_history(code)
            if df.empty or len(df) < 60:
                return []
            
            # 计算技术指标
            df = TechnicalIndicators.calculate_all_indicators(df)
            
            # 获取当前价格
            latest = df.iloc[-1]
            current_price = latest.get("close", 0)
            
            # 检查各种信号
            signal_checks = [
                self.check_ma_signal,
                self.check_macd_signal,
                self.check_rsi_signal,
                self.check_kdj_signal,
                self.check_boll_signal
            ]
            
            for check_func in signal_checks:
                signal = check_func(df)
                if signal:
                    signal["code"] = code
                    signal["name"] = name
                    signal["trigger_price"] = current_price
                    signal["trigger_time"] = datetime.now()
                    signal["status"] = "unread"
                    signals.append(signal)
            
        except Exception as e:
            logger.error(f"生成股票 {code} 信号失败: {e}")
        
        return signals
    
    def generate_signals_for_stocks(self, codes: List[str], names: Dict[str, str] = None) -> List[Dict]:
        """
        为多只股票生成信号
        
        Args:
            codes: 股票代码列表
            names: 股票名称字典 {code: name}
        
        Returns:
            List[Dict] 所有信号列表
        """
        all_signals = []
        
        for code in codes:
            name = names.get(code, code) if names else code
            signals = self.generate_signals(code, name)
            all_signals.extend(signals)
        
        logger.info(f"为 {len(codes)} 只股票生成了 {len(all_signals)} 个信号")
        
        return all_signals


# 便捷函数
def generate_signals(code: str, name: str) -> List[Dict]:
    """生成股票信号"""
    generator = SignalGenerator()
    return generator.generate_signals(code, name)


def generate_signals_for_stocks(codes: List[str], names: Dict[str, str] = None) -> List[Dict]:
    """为多只股票生成信号"""
    generator = SignalGenerator()
    return generator.generate_signals_for_stocks(codes, names)
