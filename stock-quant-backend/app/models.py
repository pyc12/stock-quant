"""
数据库模型
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, Date
from sqlalchemy.sql import func
from app.database import Base


class Stock(Base):
    """股票基础信息"""
    __tablename__ = "stocks"
    
    code = Column(String(10), primary_key=True, index=True, comment="股票代码")
    name = Column(String(50), comment="股票名称")
    industry = Column(String(50), comment="所属行业")
    sector = Column(String(50), comment="所属板块")
    list_date = Column(Date, comment="上市日期")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")


class StockDaily(Base):
    """日线数据"""
    __tablename__ = "stock_daily"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), index=True, comment="股票代码")
    date = Column(Date, index=True, comment="日期")
    open = Column(Float, comment="开盘价")
    high = Column(Float, comment="最高价")
    low = Column(Float, comment="最低价")
    close = Column(Float, comment="收盘价")
    volume = Column(Integer, comment="成交量")
    amount = Column(Float, comment="成交额")
    turnover = Column(Float, comment="换手率")
    created_at = Column(DateTime, server_default=func.now())


class StockRealtime(Base):
    """实时行情"""
    __tablename__ = "stock_realtime"
    
    code = Column(String(10), primary_key=True, comment="股票代码")
    name = Column(String(50), comment="股票名称")
    price = Column(Float, comment="当前价")
    change = Column(Float, comment="涨跌额")
    change_pct = Column(Float, comment="涨跌幅")
    open = Column(Float, comment="开盘价")
    high = Column(Float, comment="最高价")
    low = Column(Float, comment="最低价")
    pre_close = Column(Float, comment="昨收")
    volume = Column(Integer, comment="成交量")
    amount = Column(Float, comment="成交额")
    turnover = Column(Float, comment="换手率")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class Signal(Base):
    """买卖信号记录"""
    __tablename__ = "signals"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), index=True, comment="股票代码")
    name = Column(String(50), comment="股票名称")
    signal_type = Column(String(10), comment="信号类型: buy/sell")
    trigger_price = Column(Float, comment="触发价格")
    trigger_time = Column(DateTime, index=True, comment="触发时间")
    status = Column(String(10), default="unread", comment="状态: unread/read")
    reason = Column(Text, comment="信号原因")
    strategy = Column(String(50), comment="策略名称")
    created_at = Column(DateTime, server_default=func.now())


class Recommendation(Base):
    """推荐股票"""
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), index=True, comment="股票代码")
    name = Column(String(50), comment="股票名称")
    recommend_date = Column(Date, index=True, comment="推荐日期")
    reason = Column(Text, comment="推荐理由")
    score = Column(Float, comment="综合评分")
    trend_score = Column(Float, comment="趋势评分")
    volume_score = Column(Float, comment="量价评分")
    fund_score = Column(Float, comment="资金评分")
    status = Column(String(10), default="active", comment="状态: active/expired")
    created_at = Column(DateTime, server_default=func.now())


class UserStock(Base):
    """用户自选股"""
    __tablename__ = "user_stocks"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, default=1, comment="用户ID")
    code = Column(String(10), index=True, comment="股票代码")
    name = Column(String(50), comment="股票名称")
    added_at = Column(DateTime, server_default=func.now())


class UserSettings(Base):
    """用户设置"""
    __tablename__ = "user_settings"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, default=1, comment="用户ID")
    notify_enabled = Column(Boolean, default=True, comment="通知开关")
    notify_method = Column(String(20), default="web", comment="推送方式")
    strategy_params = Column(Text, comment="策略参数JSON")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
