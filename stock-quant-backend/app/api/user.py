"""
API 路由 - 用户相关
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app import crud, schemas

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/stocks")
def get_user_stocks(db: Session = Depends(get_db)):
    """获取用户自选股"""
    stocks = crud.get_user_stocks(db)
    return {"count": len(stocks), "data": stocks}


@router.post("/stocks", response_model=schemas.UserStockResponse)
def add_user_stock(
    stock: schemas.UserStockCreate,
    db: Session = Depends(get_db)
):
    """添加自选股"""
    # 获取股票名称
    stock_info = crud.get_stock(db, stock.code)
    name = stock_info.name if stock_info else stock.code
    
    user_stock = crud.add_user_stock(db, user_id=1, code=stock.code, name=name)
    return user_stock


@router.delete("/stocks/{code}")
def remove_user_stock(code: str, db: Session = Depends(get_db)):
    """删除自选股"""
    success = crud.remove_user_stock(db, user_id=1, code=code)
    if not success:
        raise HTTPException(status_code=404, detail="自选股不存在")
    return {"message": "删除成功"}


@router.get("/settings", response_model=schemas.UserSettingsResponse)
def get_user_settings(db: Session = Depends(get_db)):
    """获取用户设置"""
    settings = crud.get_user_settings(db)
    return settings


@router.put("/settings", response_model=schemas.UserSettingsResponse)
def update_user_settings(
    settings: schemas.UserSettingsUpdate,
    db: Session = Depends(get_db)
):
    """更新用户设置"""
    updated = crud.update_user_settings(db, user_id=1, settings=settings)
    return updated
