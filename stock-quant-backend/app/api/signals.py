"""
API 路由 - 信号相关
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app import crud, schemas
from app.services import SignalGenerator, generate_signals_for_stocks

router = APIRouter(prefix="/signals", tags=["signals"])


@router.get("/today")
def get_today_signals(
    signal_type: Optional[str] = Query(None, regex="^(buy|sell)$"),
    db: Session = Depends(get_db)
):
    """获取今日信号"""
    signals = crud.get_signals_today(db, signal_type=signal_type)
    return {"count": len(signals), "data": signals}


@router.get("/stock/{code}")
def get_stock_signals(
    code: str,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取股票的信号历史"""
    signals = crud.get_signals_by_code(db, code, limit=limit)
    return {"code": code, "count": len(signals), "data": signals}


@router.post("/generate")
def generate_signals_api(
    codes: List[str] = None,
    db: Session = Depends(get_db)
):
    """生成信号"""
    if codes is None:
        # 如果没有指定股票，则为用户自选股生成信号
        user_stocks = crud.get_user_stocks(db)
        codes = [stock.code for stock in user_stocks]
    
    if not codes:
        return {"message": "没有需要生成信号的股票", "count": 0}
    
    # 获取股票名称
    names = {}
    for code in codes:
        stock = crud.get_stock(db, code)
        if stock:
            names[code] = stock.name
        else:
            names[code] = code
    
    # 生成信号
    signals = generate_signals_for_stocks(codes, names)
    
    # 保存到数据库
    for signal in signals:
        crud.create_signal(db, signal)
    
    return {"message": f"成功生成 {len(signals)} 个信号", "count": len(signals), "data": signals}


@router.put("/{signal_id}/read")
def mark_signal_as_read(signal_id: int, db: Session = Depends(get_db)):
    """标记信号为已读"""
    signal = crud.mark_signal_read(db, signal_id)
    if not signal:
        raise HTTPException(status_code=404, detail="信号不存在")
    return {"message": "已标记为已读", "signal": signal}
