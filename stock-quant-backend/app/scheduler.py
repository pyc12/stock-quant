"""
定时任务调度器
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import logging
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app import crud
from app.services import DataCollector, screen_stocks, generate_signals_for_stocks
from config import DATA_UPDATE_INTERVAL, DAILY_UPDATE_TIME

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def update_realtime_quotes():
    """更新实时行情"""
    logger.info("开始更新实时行情...")
    db = SessionLocal()
    try:
        collector = DataCollector()
        quotes = collector.get_realtime_quotes()
        if quotes:
            count = crud.bulk_update_stock_realtime(db, quotes)
            logger.info(f"更新了 {count} 条实时行情")
    except Exception as e:
        logger.error(f"更新实时行情失败: {e}")
    finally:
        db.close()


def update_stock_list():
    """更新股票列表"""
    logger.info("开始更新股票列表...")
    db = SessionLocal()
    try:
        collector = DataCollector()
        stocks = collector.get_stock_list()
        if stocks:
            # 清空旧数据
            db.query(crud.models.Stock).delete()
            db.commit()
            
            # 插入新数据
            count = crud.bulk_create_stocks(db, stocks)
            logger.info(f"更新了 {count} 只股票")
    except Exception as e:
        logger.error(f"更新股票列表失败: {e}")
    finally:
        db.close()


def generate_daily_recommendations():
    """生成每日推荐"""
    logger.info("开始生成每日推荐...")
    db = SessionLocal()
    try:
        # 过期旧推荐
        crud.expire_old_recommendations(db)
        
        # 扫描全市场
        recommendations = screen_stocks(top_n=10)
        if recommendations:
            count = crud.bulk_create_recommendations(db, recommendations)
            logger.info(f"推荐了 {count} 只股票")
    except Exception as e:
        logger.error(f"生成每日推荐失败: {e}")
    finally:
        db.close()


def generate_daily_signals():
    """生成每日信号"""
    logger.info("开始生成每日信号...")
    db = SessionLocal()
    try:
        # 获取用户自选股
        user_stocks = crud.get_user_stocks(db)
        if not user_stocks:
            logger.info("没有自选股，跳过信号生成")
            return
        
        codes = [stock.code for stock in user_stocks]
        names = {stock.code: stock.name for stock in user_stocks}
        
        # 生成信号
        signals = generate_signals_for_stocks(codes, names)
        
        # 保存到数据库
        for signal in signals:
            crud.create_signal(db, signal)
        
        logger.info(f"生成了 {len(signals)} 个信号")
    except Exception as e:
        logger.error(f"生成每日信号失败: {e}")
    finally:
        db.close()


def init_scheduler():
    """初始化定时任务"""
    # 每分钟更新实时行情（交易时间）
    scheduler.add_job(
        update_realtime_quotes,
        'interval',
        seconds=DATA_UPDATE_INTERVAL,
        id='update_realtime_quotes'
    )
    
    # 每日更新股票列表（收盘后）
    scheduler.add_job(
        update_stock_list,
        CronTrigger(hour=16, minute=0),
        id='update_stock_list'
    )
    
    # 每日生成推荐（收盘后）
    scheduler.add_job(
        generate_daily_recommendations,
        CronTrigger(hour=16, minute=30),
        id='generate_daily_recommendations'
    )
    
    # 每日生成信号（开盘前和收盘后）
    scheduler.add_job(
        generate_daily_signals,
        CronTrigger(hour=9, minute=15),
        id='generate_signals_morning'
    )
    scheduler.add_job(
        generate_daily_signals,
        CronTrigger(hour=15, minute=30),
        id='generate_signals_afternoon'
    )
    
    logger.info("定时任务初始化完成")


def start_scheduler():
    """启动定时任务"""
    init_scheduler()
    scheduler.start()
    logger.info("定时任务调度器已启动")


def stop_scheduler():
    """停止定时任务"""
    scheduler.shutdown()
    logger.info("定时任务调度器已停止")


if __name__ == "__main__":
    # 测试运行
    logging.basicConfig(level=logging.INFO)
    
    print("测试：更新股票列表")
    update_stock_list()
    
    print("测试：更新实时行情")
    update_realtime_quotes()
    
    print("测试：生成推荐")
    generate_daily_recommendations()
