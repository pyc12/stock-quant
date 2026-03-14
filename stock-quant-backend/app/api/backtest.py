"""
API 路由 - 回测相关
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app import schemas
from app.services import DataCollector, calculate_indicators

router = APIRouter(prefix="/backtest", tags=["backtest"])


@router.post("/")
def run_backtest(request: schemas.BacktestRequest, db: Session = Depends(get_db)):
    """
    运行策略回测
    
    支持的策略：
    - ma_cross: 均线交叉策略
    - macd: MACD策略
    - rsi: RSI策略
    - kdj: KDJ策略
    """
    # 获取历史数据
    collector = DataCollector()
    start_str = request.start_date.strftime("%Y%m%d")
    end_str = request.end_date.strftime("%Y%m%d")
    df = collector.get_stock_history(request.code, start_str, end_str)
    
    if df.empty:
        raise HTTPException(status_code=404, detail="无法获取历史数据")
    
    # 计算技术指标
    df = calculate_indicators(df)
    
    # 根据策略运行回测
    if request.strategy == "ma_cross":
        return backtest_ma_cross(df, request)
    elif request.strategy == "macd":
        return backtest_macd(df, request)
    elif request.strategy == "rsi":
        return backtest_rsi(df, request)
    elif request.strategy == "kdj":
        return backtest_kdj(df, request)
    else:
        raise HTTPException(status_code=400, detail="不支持的策略类型")


def backtest_ma_cross(df, request):
    """均线交叉策略回测"""
    trades = []
    position = False
    buy_price = 0
    buy_date = None
    
    for i in range(1, len(df)):
        prev = df.iloc[i-1]
        curr = df.iloc[i]
        
        # 金叉买入
        if not position and prev["ma5"] <= prev["ma10"] and curr["ma5"] > curr["ma10"]:
            position = True
            buy_price = curr["close"]
            buy_date = curr["date"]
            trades.append({
                "type": "buy",
                "date": curr["date"] if hasattr(curr["date"], 'isoformat') else str(curr["date"]),
                "price": curr["close"],
                "reason": "MA5上穿MA10"
            })
        
        # 死叉卖出
        elif position and prev["ma5"] >= prev["ma10"] and curr["ma5"] < curr["ma10"]:
            position = False
            sell_price = curr["close"]
            profit = (sell_price - buy_price) / buy_price * 100
            trades.append({
                "type": "sell",
                "date": curr["date"] if hasattr(curr["date"], 'isoformat') else str(curr["date"]),
                "price": curr["close"],
                "profit": round(profit, 2),
                "reason": "MA5下穿MA10"
            })
    
    # 计算收益
    return calculate_backtest_result(df, trades, request)


def backtest_macd(df, request):
    """MACD策略回测"""
    trades = []
    position = False
    buy_price = 0
    
    for i in range(1, len(df)):
        prev = df.iloc[i-1]
        curr = df.iloc[i]
        
        # MACD金叉买入
        if not position and prev["macd_hist"] <= 0 and curr["macd_hist"] > 0:
            position = True
            buy_price = curr["close"]
            trades.append({
                "type": "buy",
                "date": curr["date"] if hasattr(curr["date"], 'isoformat') else str(curr["date"]),
                "price": curr["close"],
                "reason": "MACD金叉"
            })
        
        # MACD死叉卖出
        elif position and prev["macd_hist"] >= 0 and curr["macd_hist"] < 0:
            position = False
            sell_price = curr["close"]
            profit = (sell_price - buy_price) / buy_price * 100
            trades.append({
                "type": "sell",
                "date": curr["date"] if hasattr(curr["date"], 'isoformat') else str(curr["date"]),
                "price": curr["close"],
                "profit": round(profit, 2),
                "reason": "MACD死叉"
            })
    
    return calculate_backtest_result(df, trades, request)


def backtest_rsi(df, request):
    """RSI策略回测"""
    trades = []
    position = False
    buy_price = 0
    
    for i in range(1, len(df)):
        prev = df.iloc[i-1]
        curr = df.iloc[i]
        
        # RSI超卖买入
        if not position and prev["rsi"] <= 30 and curr["rsi"] > 30:
            position = True
            buy_price = curr["close"]
            trades.append({
                "type": "buy",
                "date": curr["date"] if hasattr(curr["date"], 'isoformat') else str(curr["date"]),
                "price": curr["close"],
                "reason": "RSI超卖反弹"
            })
        
        # RSI超买卖出
        elif position and curr["rsi"] > 70:
            position = False
            sell_price = curr["close"]
            profit = (sell_price - buy_price) / buy_price * 100
            trades.append({
                "type": "sell",
                "date": curr["date"] if hasattr(curr["date"], 'isoformat') else str(curr["date"]),
                "price": curr["close"],
                "profit": round(profit, 2),
                "reason": "RSI超买"
            })
    
    return calculate_backtest_result(df, trades, request)


def backtest_kdj(df, request):
    """KDJ策略回测"""
    trades = []
    position = False
    buy_price = 0
    
    for i in range(1, len(df)):
        prev = df.iloc[i-1]
        curr = df.iloc[i]
        
        # KDJ金叉买入
        if not position and prev["k"] <= prev["d"] and curr["k"] > curr["d"]:
            position = True
            buy_price = curr["close"]
            trades.append({
                "type": "buy",
                "date": curr["date"] if hasattr(curr["date"], 'isoformat') else str(curr["date"]),
                "price": curr["close"],
                "reason": "KDJ金叉"
            })
        
        # KDJ死叉卖出
        elif position and prev["k"] >= prev["d"] and curr["k"] < curr["d"]:
            position = False
            sell_price = curr["close"]
            profit = (sell_price - buy_price) / buy_price * 100
            trades.append({
                "type": "sell",
                "date": curr["date"] if hasattr(curr["date"], 'isoformat') else str(curr["date"]),
                "price": curr["close"],
                "profit": round(profit, 2),
                "reason": "KDJ死叉"
            })
    
    return calculate_backtest_result(df, trades, request)


def calculate_backtest_result(df, trades, request):
    """计算回测结果"""
    if not trades:
        return {
            "code": request.code,
            "strategy": request.strategy,
            "start_date": request.start_date,
            "end_date": request.end_date,
            "total_return": 0,
            "annual_return": 0,
            "max_drawdown": 0,
            "win_rate": 0,
            "trade_count": 0,
            "trades": []
        }
    
    # 计算总收益
    total_profit = 0
    win_count = 0
    total_trades = 0
    
    for trade in trades:
        if trade["type"] == "sell":
            total_profit += trade["profit"]
            total_trades += 1
            if trade["profit"] > 0:
                win_count += 1
    
    # 计算年化收益
    days = (request.end_date - request.start_date).days
    annual_return = (total_profit / days * 365) if days > 0 else 0
    
    # 计算最大回撤
    max_drawdown = 0
    peak = df.iloc[0]["close"]
    for _, row in df.iterrows():
        if row["close"] > peak:
            peak = row["close"]
        drawdown = (peak - row["close"]) / peak * 100
        if drawdown > max_drawdown:
            max_drawdown = drawdown
    
    # 计算胜率
    win_rate = (win_count / total_trades * 100) if total_trades > 0 else 0
    
    return {
        "code": request.code,
        "strategy": request.strategy,
        "start_date": request.start_date,
        "end_date": request.end_date,
        "total_return": round(total_profit, 2),
        "annual_return": round(annual_return, 2),
        "max_drawdown": round(max_drawdown, 2),
        "win_rate": round(win_rate, 2),
        "trade_count": total_trades,
        "trades": trades
    }
