"""
API 路由初始化
"""
from fastapi import APIRouter
from app.api import stocks, signals, recommendations, user, backtest

api_router = APIRouter()

# 注册各个路由模块
api_router.include_router(stocks.router)
api_router.include_router(signals.router)
api_router.include_router(recommendations.router)
api_router.include_router(user.router)
api_router.include_router(backtest.router)
