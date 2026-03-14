"""
Pydantic 模型（数据验证和序列化）
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date


# ============ 股票相关 ============
class StockBase(BaseModel):
    code: str
    name: str
    industry: Optional[str] = None
    sector: Optional[str] = None


class StockResponse(StockBase):
    list_date: Optional[date] = None
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ============ 实时行情相关 ============
class StockRealtimeBase(BaseModel):
    code: str
    name: str
    price: float
    change: float
    change_pct: float
    open: float
    high: float
    low: float
    pre_close: float
    volume: int
    amount: float
    turnover: Optional[float] = None


class StockRealtimeResponse(StockRealtimeBase):
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ============ 日线数据相关 ============
class StockDailyBase(BaseModel):
    code: str
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: int
    amount: float
    turnover: Optional[float] = None


class StockDailyResponse(StockDailyBase):
    id: int
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ============ 信号相关 ============
class SignalBase(BaseModel):
    code: str
    name: str
    signal_type: str
    trigger_price: float
    trigger_time: datetime
    reason: str
    strategy: Optional[str] = None


class SignalResponse(SignalBase):
    id: int
    status: str
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ============ 推荐股票相关 ============
class RecommendationBase(BaseModel):
    code: str
    name: str
    recommend_date: date
    reason: str
    score: float


class RecommendationResponse(RecommendationBase):
    id: int
    trend_score: Optional[float] = None
    volume_score: Optional[float] = None
    fund_score: Optional[float] = None
    status: str
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ============ 用户自选股相关 ============
class UserStockCreate(BaseModel):
    code: str


class UserStockResponse(BaseModel):
    id: int
    code: str
    name: str
    added_at: datetime
    
    class Config:
        from_attributes = True


# ============ 用户设置相关 ============
class UserSettingsUpdate(BaseModel):
    notify_enabled: Optional[bool] = None
    notify_method: Optional[str] = None
    strategy_params: Optional[str] = None


class UserSettingsResponse(BaseModel):
    id: int
    user_id: int
    notify_enabled: bool
    notify_method: str
    strategy_params: Optional[str] = None
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ============ 回测相关 ============
class BacktestRequest(BaseModel):
    code: str
    start_date: date
    end_date: date
    strategy: str
    params: Optional[dict] = None


class BacktestResponse(BaseModel):
    code: str
    strategy: str
    start_date: date
    end_date: date
    total_return: float
    annual_return: float
    max_drawdown: float
    win_rate: float
    trade_count: int
    trades: List[dict]


# ============ 股票详情相关 ============
class StockDetailResponse(BaseModel):
    """股票详情响应"""
    stock: StockResponse
    realtime: Optional[StockRealtimeResponse] = None
    signals: List[SignalResponse] = []
    recommendations: List[RecommendationResponse] = []


# ============ 通用响应 ============
class MessageResponse(BaseModel):
    message: str
    success: bool = True
