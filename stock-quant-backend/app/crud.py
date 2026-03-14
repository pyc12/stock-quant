"""
数据库 CRUD 操作
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from datetime import datetime, date, timedelta
from typing import List, Optional

from app import models, schemas


# ============ 股票基础信息 CRUD ============
def get_stock(db: Session, code: str) -> Optional[models.Stock]:
    """获取单个股票信息"""
    return db.query(models.Stock).filter(models.Stock.code == code).first()


def get_stocks(db: Session, skip: int = 0, limit: int = 100) -> List[models.Stock]:
    """获取股票列表"""
    return db.query(models.Stock).offset(skip).limit(limit).all()


def create_stock(db: Session, stock: schemas.StockBase) -> models.Stock:
    """创建股票"""
    db_stock = models.Stock(**stock.model_dump())
    db.add(db_stock)
    db.commit()
    db.refresh(db_stock)
    return db_stock


def bulk_create_stocks(db: Session, stocks: List[dict]) -> int:
    """批量创建股票"""
    db_stocks = [models.Stock(**stock) for stock in stocks]
    db.add_all(db_stocks)
    db.commit()
    return len(db_stocks)


# ============ 日线数据 CRUD ============
def get_stock_daily(
    db: Session, 
    code: str, 
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = 100
) -> List[models.StockDaily]:
    """获取日线数据"""
    query = db.query(models.StockDaily).filter(models.StockDaily.code == code)
    if start_date:
        query = query.filter(models.StockDaily.date >= start_date)
    if end_date:
        query = query.filter(models.StockDaily.date <= end_date)
    return query.order_by(desc(models.StockDaily.date)).limit(limit).all()


def create_stock_daily(db: Session, daily: dict) -> models.StockDaily:
    """创建日线数据"""
    db_daily = models.StockDaily(**daily)
    db.add(db_daily)
    db.commit()
    db.refresh(db_daily)
    return db_daily


def bulk_create_stock_daily(db: Session, daily_list: List[dict]) -> int:
    """批量创建日线数据"""
    db_dailies = [models.StockDaily(**daily) for daily in daily_list]
    db.add_all(db_dailies)
    db.commit()
    return len(db_dailies)


# ============ 实时行情 CRUD ============
def get_stock_realtime(db: Session, code: str) -> Optional[models.StockRealtime]:
    """获取实时行情"""
    return db.query(models.StockRealtime).filter(models.StockRealtime.code == code).first()


def get_stocks_realtime(db: Session, codes: List[str] = None) -> List[models.StockRealtime]:
    """获取多个股票实时行情"""
    query = db.query(models.StockRealtime)
    if codes:
        query = query.filter(models.StockRealtime.code.in_(codes))
    return query.all()


def update_stock_realtime(db: Session, code: str, realtime_data: dict) -> models.StockRealtime:
    """更新实时行情"""
    db_realtime = db.query(models.StockRealtime).filter(models.StockRealtime.code == code).first()
    if db_realtime:
        for key, value in realtime_data.items():
            setattr(db_realtime, key, value)
        db_realtime.updated_at = datetime.now()
    else:
        db_realtime = models.StockRealtime(code=code, **realtime_data)
        db.add(db_realtime)
    db.commit()
    db.refresh(db_realtime)
    return db_realtime


def bulk_update_stock_realtime(db: Session, realtime_list: List[dict]) -> int:
    """批量更新实时行情"""
    count = 0
    for realtime_data in realtime_list:
        code = realtime_data.pop("code")
        update_stock_realtime(db, code, realtime_data)
        count += 1
    return count


# ============ 信号 CRUD ============
def get_signals_today(db: Session, signal_type: Optional[str] = None) -> List[models.Signal]:
    """获取今日信号"""
    today = date.today()
    query = db.query(models.Signal).filter(
        models.Signal.trigger_time >= datetime.combine(today, datetime.min.time())
    )
    if signal_type:
        query = query.filter(models.Signal.signal_type == signal_type)
    return query.order_by(desc(models.Signal.trigger_time)).all()


def get_signals_by_code(db: Session, code: str, limit: int = 20) -> List[models.Signal]:
    """获取股票的信号历史"""
    return db.query(models.Signal).filter(
        models.Signal.code == code
    ).order_by(desc(models.Signal.trigger_time)).limit(limit).all()


def create_signal(db: Session, signal: dict) -> models.Signal:
    """创建信号"""
    db_signal = models.Signal(**signal)
    db.add(db_signal)
    db.commit()
    db.refresh(db_signal)
    return db_signal


def mark_signal_read(db: Session, signal_id: int) -> models.Signal:
    """标记信号为已读"""
    db_signal = db.query(models.Signal).filter(models.Signal.id == signal_id).first()
    if db_signal:
        db_signal.status = "read"
        db.commit()
        db.refresh(db_signal)
    return db_signal


# ============ 推荐股票 CRUD ============
def get_recommendations_today(db: Session) -> List[models.Recommendation]:
    """获取今日推荐"""
    today = date.today()
    return db.query(models.Recommendation).filter(
        models.Recommendation.recommend_date == today,
        models.Recommendation.status == "active"
    ).order_by(desc(models.Recommendation.score)).all()


def get_recommendations_by_code(db: Session, code: str) -> List[models.Recommendation]:
    """获取股票的推荐历史"""
    return db.query(models.Recommendation).filter(
        models.Recommendation.code == code
    ).order_by(desc(models.Recommendation.recommend_date)).all()


def create_recommendation(db: Session, recommendation: dict) -> models.Recommendation:
    """创建推荐"""
    db_rec = models.Recommendation(**recommendation)
    db.add(db_rec)
    db.commit()
    db.refresh(db_rec)
    return db_rec


def bulk_create_recommendations(db: Session, recommendations: List[dict]) -> int:
    """批量创建推荐"""
    db_recs = [models.Recommendation(**rec) for rec in recommendations]
    db.add_all(db_recs)
    db.commit()
    return len(db_recs)


def expire_old_recommendations(db: Session) -> int:
    """过期旧的推荐"""
    today = date.today()
    expired = db.query(models.Recommendation).filter(
        models.Recommendation.recommend_date < today,
        models.Recommendation.status == "active"
    ).update({"status": "expired"})
    db.commit()
    return expired


# ============ 用户自选股 CRUD ============
def get_user_stocks(db: Session, user_id: int = 1) -> List[models.UserStock]:
    """获取用户自选股"""
    return db.query(models.UserStock).filter(
        models.UserStock.user_id == user_id
    ).all()


def add_user_stock(db: Session, user_id: int, code: str, name: str) -> models.UserStock:
    """添加自选股"""
    # 检查是否已存在
    existing = db.query(models.UserStock).filter(
        models.UserStock.user_id == user_id,
        models.UserStock.code == code
    ).first()
    if existing:
        return existing
    
    db_user_stock = models.UserStock(user_id=user_id, code=code, name=name)
    db.add(db_user_stock)
    db.commit()
    db.refresh(db_user_stock)
    return db_user_stock


def remove_user_stock(db: Session, user_id: int, code: str) -> bool:
    """删除自选股"""
    deleted = db.query(models.UserStock).filter(
        models.UserStock.user_id == user_id,
        models.UserStock.code == code
    ).delete()
    db.commit()
    return deleted > 0


# ============ 用户设置 CRUD ============
def get_user_settings(db: Session, user_id: int = 1) -> models.UserSettings:
    """获取用户设置"""
    settings = db.query(models.UserSettings).filter(
        models.UserSettings.user_id == user_id
    ).first()
    if not settings:
        # 创建默认设置
        settings = models.UserSettings(user_id=user_id)
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


def update_user_settings(db: Session, user_id: int, settings: schemas.UserSettingsUpdate) -> models.UserSettings:
    """更新用户设置"""
    db_settings = get_user_settings(db, user_id)
    update_data = settings.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_settings, key, value)
    db.commit()
    db.refresh(db_settings)
    return db_settings
