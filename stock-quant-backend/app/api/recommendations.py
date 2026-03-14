"""
API 路由 - 推荐股票相关
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app import crud, schemas
from app.services import StockScreener, screen_stocks

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/today")
def get_today_recommendations(db: Session = Depends(get_db)):
    """获取今日推荐股票"""
    recommendations = crud.get_recommendations_today(db)
    return {"count": len(recommendations), "data": recommendations}


@router.get("/stock/{code}")
def get_stock_recommendations(
    code: str,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取股票的推荐历史"""
    recommendations = crud.get_recommendations_by_code(db, code)
    return {"code": code, "count": len(recommendations), "data": recommendations}


@router.post("/refresh")
def refresh_recommendations(
    top_n: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """刷新推荐股票（重新扫描全市场）"""
    # 过期旧推荐
    crud.expire_old_recommendations(db)
    
    # 扫描全市场
    recommendations = screen_stocks(top_n)
    
    if not recommendations:
        return {"message": "没有找到符合条件的股票", "count": 0}
    
    # 保存到数据库
    count = crud.bulk_create_recommendations(db, recommendations)
    
    return {"message": f"成功推荐 {count} 只股票", "count": count, "data": recommendations}


@router.post("/scan")
def scan_stocks(top_n: int = Query(10, ge=1, le=50)):
    """扫描股票（不保存，仅预览）"""
    recommendations = screen_stocks(top_n)
    return {"count": len(recommendations), "data": recommendations}
