"""
选股推荐服务
扫描全市场，筛选短期潜力股
"""
import pandas as pd
import numpy as np
from datetime import datetime, date
from typing import List, Dict, Optional
import logging

from app.services.data_collector import DataCollector
from app.services.technical_indicators import TechnicalIndicators
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import RECOMMENDATION_TOP_N

logger = logging.getLogger(__name__)


class StockScreener:
    """选股筛选器"""
    
    def __init__(self):
        self.data_collector = DataCollector()
    
    def calculate_trend_score(self, df: pd.DataFrame) -> float:
        """
        计算趋势评分（0-100）
        
        评分标准：
        - MA5 > MA10 > MA20 多头排列（30分）
        - 价格在均线上方（20分）
        - 均线向上发散（20分）
        - 近期涨幅适中（30分）
        """
        if df.empty or len(df) < 30:
            return 0
        
        score = 0
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 1. 多头排列检查（MA5 > MA10 > MA20）
        ma5 = latest.get("ma5", 0)
        ma10 = latest.get("ma10", 0)
        ma20 = latest.get("ma20", 0)
        
        if ma5 > ma10 > ma20:
            score += 30
        elif ma5 > ma10 or ma10 > ma20:
            score += 15
        
        # 2. 价格在均线上方
        close = latest.get("close", 0)
        if close > ma5 > 0:
            score += 10
        if close > ma10 > 0:
            score += 10
        
        # 3. 均线向上发散（短期均线斜率为正）
        if len(df) >= 5:
            ma5_slope = (df.iloc[-1]["ma5"] - df.iloc[-5]["ma5"]) / df.iloc[-5]["ma5"] if df.iloc[-5]["ma5"] != 0 else 0
            if ma5_slope > 0.02:  # 5天内上涨超过2%
                score += 20
            elif ma5_slope > 0:
                score += 10
        
        # 4. 近期涨幅适中（5天内涨幅在 5%-20% 之间）
        if len(df) >= 5:
            recent_return = (df.iloc[-1]["close"] - df.iloc[-5]["close"]) / df.iloc[-5]["close"]
            if 0.05 <= recent_return <= 0.20:
                score += 30
            elif 0 < recent_return < 0.05:
                score += 20
            elif recent_return > 0.20:
                score += 10  # 涨幅过大，可能追高风险
        
        return min(score, 100)
    
    def calculate_volume_score(self, df: pd.DataFrame) -> float:
        """
        计算量价配合评分（0-100）
        
        评分标准：
        - 放量上涨（40分）
        - 缩量回调（30分）
        - 成交量活跃（30分）
        """
        if df.empty or len(df) < 10:
            return 0
        
        score = 0
        latest = df.iloc[-1]
        
        # 1. 放量上涨检查
        volume = latest.get("volume", 0)
        volume_ma5 = latest.get("volume_ma5", 0)
        close = latest.get("close", 0)
        prev_close = df.iloc[-2].get("close", 0) if len(df) >= 2 else close
        
        price_change = (close - prev_close) / prev_close if prev_close != 0 else 0
        volume_ratio = volume / volume_ma5 if volume_ma5 != 0 else 1
        
        # 放量上涨
        if price_change > 0 and volume_ratio > 1.5:
            score += 40
        elif price_change > 0 and volume_ratio > 1:
            score += 30
        elif price_change > 0:
            score += 20
        
        # 2. 缩量回调（近期有放量上涨，现在缩量回调）
        if len(df) >= 5:
            # 检查前3天是否有放量
            recent_volume = df.iloc[-4:-1]["volume"].mean()
            if volume < recent_volume * 0.7 and price_change < 0:
                score += 30  # 缩量回调，可能是买点
        
        # 3. 成交量活跃（换手率适中）
        turnover = latest.get("turnover", 0)
        if 3 <= turnover <= 10:  # 换手率在 3%-10% 之间
            score += 30
        elif turnover > 10:
            score += 20  # 换手率过高，可能风险较大
        elif turnover > 1:
            score += 15
        
        return min(score, 100)
    
    def calculate_fund_score(self, code: str, fund_flow_df: pd.DataFrame = None) -> float:
        """
        计算资金关注评分（0-100）
        
        评分标准：
        - 主力资金净流入（50分）
        - 大单净流入（30分）
        - 散户流出（20分）
        """
        if fund_flow_df is None or fund_flow_df.empty:
            return 50  # 默认中等分数
        
        score = 50
        
        try:
            # 查找该股票的资金流向数据
            stock_flow = fund_flow_df[fund_flow_df["代码"] == code]
            if stock_flow.empty:
                return 50
            
            flow = stock_flow.iloc[0]
            
            # 主力净流入
            main_net_inflow = flow.get("主力净流入", 0)
            if main_net_inflow > 0:
                score += 30
            elif main_net_inflow < 0:
                score -= 20
            
            # 超大单净流入
            super_net_inflow = flow.get("超大单净流入", 0)
            if super_net_inflow > 0:
                score += 20
            
        except Exception as e:
            logger.warning(f"计算资金评分失败 {code}: {e}")
        
        return max(0, min(score, 100))
    
    def calculate_technical_score(self, df: pd.DataFrame) -> float:
        """
        计算技术形态评分（0-100）
        
        评分标准：
        - MACD 金叉或即将金叉（30分）
        - RSI 在合理区间（30分）
        - KDJ 金叉或超卖（40分）
        """
        if df.empty or len(df) < 30:
            return 0
        
        score = 0
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 1. MACD 检查
        macd = latest.get("macd", 0)
        macd_signal = latest.get("macd_signal", 0)
        macd_hist = latest.get("macd_hist", 0)
        prev_macd_hist = prev.get("macd_hist", 0)
        
        # MACD 金叉
        if prev_macd_hist < 0 and macd_hist > 0:
            score += 30
        # MACD 即将金叉
        elif macd_hist < 0 and macd_hist > prev_macd_hist:
            score += 20
        # MACD 在零轴上方
        elif macd > 0:
            score += 15
        
        # 2. RSI 检查
        rsi = latest.get("rsi", 50)
        if 30 <= rsi <= 70:  # RSI 在合理区间
            score += 30
        elif rsi < 30:  # 超卖
            score += 25
        elif rsi > 70:  # 超买
            score += 10
        
        # 3. KDJ 检查
        k = latest.get("k", 50)
        d = latest.get("d", 50)
        j = latest.get("j", 50)
        prev_k = prev.get("k", 50)
        prev_d = prev.get("d", 50)
        
        # KDJ 金叉
        if prev_k < prev_d and k > d:
            score += 40
        # KDJ 超卖
        elif j < 20:
            score += 30
        # KDJ 在合理区间
        elif 20 <= j <= 80:
            score += 20
        
        return min(score, 100)
    
    def screen_stock(self, code: str, name: str, fund_flow_df: pd.DataFrame = None) -> Optional[Dict]:
        """
        筛选单只股票
        
        Args:
            code: 股票代码
            name: 股票名称
            fund_flow_df: 资金流向数据
        
        Returns:
            Dict 推荐信息，如果不符合条件则返回 None
        """
        try:
            # 获取历史数据
            df = self.data_collector.get_stock_history(code)
            if df.empty or len(df) < 60:
                return None
            
            # 计算技术指标
            df = TechnicalIndicators.calculate_all_indicators(df)
            
            # 计算各项评分
            trend_score = self.calculate_trend_score(df)
            volume_score = self.calculate_volume_score(df)
            fund_score = self.calculate_fund_score(code, fund_flow_df)
            technical_score = self.calculate_technical_score(df)
            
            # 综合评分（加权平均）
            total_score = (
                trend_score * 0.3 +
                volume_score * 0.25 +
                fund_score * 0.2 +
                technical_score * 0.25
            )
            
            # 过滤：综合评分低于 60 分的不推荐
            if total_score < 60:
                return None
            
            # 生成推荐理由
            reasons = []
            if trend_score >= 70:
                reasons.append("趋势向上")
            if volume_score >= 70:
                reasons.append("量价配合良好")
            if fund_score >= 70:
                reasons.append("资金关注度高")
            if technical_score >= 70:
                reasons.append("技术形态佳")
            
            reason = "、".join(reasons) if reasons else "综合评分较高"
            
            return {
                "code": code,
                "name": name,
                "recommend_date": date.today(),
                "reason": reason,
                "score": round(total_score, 2),
                "trend_score": round(trend_score, 2),
                "volume_score": round(volume_score, 2),
                "fund_score": round(fund_score, 2),
                "status": "active"
            }
            
        except Exception as e:
            logger.error(f"筛选股票 {code} 失败: {e}")
            return None
    
    def screen_all_stocks(self, top_n: int = None) -> List[Dict]:
        """
        扫描全市场，筛选推荐股票
        
        Args:
            top_n: 返回前 N 只股票
        
        Returns:
            List[Dict] 推荐股票列表
        """
        top_n = top_n or RECOMMENDATION_TOP_N
        
        logger.info("开始扫描全市场...")
        
        # 获取股票列表
        stocks = self.data_collector.get_stock_list()
        if not stocks:
            logger.error("获取股票列表失败")
            return []
        
        # 获取资金流向数据
        fund_flow_df = self.data_collector.get_fund_flow()
        
        # 筛选股票
        recommendations = []
        total = len(stocks)
        
        for i, stock in enumerate(stocks):
            code = stock["code"]
            name = stock["name"]
            
            # 过滤 ST 股票
            if "ST" in name or "st" in name:
                continue
            
            # 过滤退市股票
            if "退" in name:
                continue
            
            # 筛选
            rec = self.screen_stock(code, name, fund_flow_df)
            if rec:
                recommendations.append(rec)
            
            # 进度日志
            if (i + 1) % 100 == 0:
                logger.info(f"已扫描 {i + 1}/{total} 只股票，筛选出 {len(recommendations)} 只")
        
        # 按评分排序
        recommendations.sort(key=lambda x: x["score"], reverse=True)
        
        # 返回 Top N
        top_recommendations = recommendations[:top_n]
        
        logger.info(f"扫描完成，推荐 {len(top_recommendations)} 只股票")
        
        return top_recommendations


# 便捷函数
def screen_stocks(top_n: int = 10) -> List[Dict]:
    """筛选推荐股票"""
    screener = StockScreener()
    return screener.screen_all_stocks(top_n)
