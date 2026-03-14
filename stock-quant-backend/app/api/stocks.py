"""
API 路由 - 股票相关
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app import crud, schemas
from app.services import DataCollector, calculate_indicators, get_latest_indicators

router = APIRouter(prefix="/stocks", tags=["stocks"])


@router.get("/list", response_model=List[schemas.StockResponse])
def get_stock_list(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """获取股票列表"""
    stocks = crud.get_stocks(db, skip=skip, limit=limit)
    return stocks


@router.get("/{code}", response_model=schemas.StockResponse)
def get_stock(code: str, db: Session = Depends(get_db)):
    """获取单个股票信息"""
    stock = crud.get_stock(db, code)
    if not stock:
        raise HTTPException(status_code=404, detail="股票不存在")
    return stock


@router.get("/realtime/all")
def get_all_realtime_quotes():
    """获取所有股票实时行情"""
    collector = DataCollector()
    quotes = collector.get_realtime_quotes()
    return {"count": len(quotes), "data": quotes}


@router.get("/realtime/{code}")
def get_realtime_quote(code: str, db: Session = Depends(get_db)):
    """获取单只股票实时行情"""
    # 先从数据库获取
    db_realtime = crud.get_stock_realtime(db, code)
    if db_realtime:
        return db_realtime
    
    # 数据库没有则实时获取
    collector = DataCollector()
    quotes = collector.get_realtime_quotes([code])
    if quotes:
        return quotes[0]
    
    raise HTTPException(status_code=404, detail="无法获取行情数据")


@router.get("/{code}/daily")
def get_stock_daily(
    code: str,
    days: int = Query(60, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """获取股票日线数据"""
    # 先从数据库获取
    db_daily = crud.get_stock_daily(db, code, limit=days)
    if db_daily:
        return {"code": code, "count": len(db_daily), "data": db_daily}
    
    # 数据库没有则实时获取
    collector = DataCollector()
    df = collector.get_stock_history(code)
    if df.empty:
        raise HTTPException(status_code=404, detail="无法获取日线数据")
    
    # 计算技术指标
    df = calculate_indicators(df)
    
    # 转换为字典列表
    daily_list = []
    for _, row in df.iterrows():
        daily_list.append({
            "date": row["date"] if hasattr(row["date"], 'isoformat') else row["date"],
            "open": row["open"],
            "high": row["high"],
            "low": row["low"],
            "close": row["close"],
            "volume": row["volume"],
            "amount": row["amount"]
        })
    
    return {"code": code, "count": len(daily_list), "data": daily_list}


@router.get("/{code}/indicators")
def get_stock_indicators(code: str):
    """获取股票技术指标"""
    collector = DataCollector()
    df = collector.get_stock_history(code)
    if df.empty:
        raise HTTPException(status_code=404, detail="无法获取股票数据")
    
    # 计算技术指标
    df = calculate_indicators(df)
    
    # 获取最新指标
    indicators = get_latest_indicators(df)
    
    return {"code": code, "indicators": indicators}


@router.get("/{code}/detail")
def get_stock_detail(code: str, db: Session = Depends(get_db)):
    """获取股票详情（包含行情、信号、推荐）"""
    # 获取股票基础信息
    stock = crud.get_stock(db, code)
    
    # 获取实时行情
    realtime = crud.get_stock_realtime(db, code)
    
    # 获取信号
    signals = crud.get_signals_by_code(db, code, limit=10)
    
    # 获取推荐
    recommendations = crud.get_recommendations_by_code(db, code)
    
    return {
        "stock": stock,
        "realtime": realtime,
        "signals": signals,
        "recommendations": recommendations
    }
