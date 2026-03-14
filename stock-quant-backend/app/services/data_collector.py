"""
数据采集服务
使用 akshare 获取 A股数据
"""
import akshare as ak
import pandas as pd
from datetime import datetime, date, timedelta
from typing import List, Optional, Dict
import logging

logger = logging.getLogger(__name__)


class DataCollector:
    """数据采集器"""
    
    @staticmethod
    def get_stock_list() -> List[Dict]:
        """获取 A股股票列表"""
        try:
            # 获取 A股列表
            df = ak.stock_zh_a_spot_em()
            stocks = []
            for _, row in df.iterrows():
                stocks.append({
                    "code": row["代码"],
                    "name": row["名称"],
                    "industry": row.get("行业", ""),
                    "sector": row.get("板块", "")
                })
            logger.info(f"获取到 {len(stocks)} 只股票")
            return stocks
        except Exception as e:
            logger.error(f"获取股票列表失败: {e}")
            return []
    
    @staticmethod
    def get_realtime_quotes(codes: List[str] = None) -> List[Dict]:
        """获取实时行情"""
        try:
            df = ak.stock_zh_a_spot_em()
            
            if codes:
                df = df[df["代码"].isin(codes)]
            
            quotes = []
            for _, row in df.iterrows():
                try:
                    quote = {
                        "code": row["代码"],
                        "name": row["名称"],
                        "price": float(row["最新价"]) if row["最新价"] else 0,
                        "change": float(row["涨跌额"]) if row["涨跌额"] else 0,
                        "change_pct": float(row["涨跌幅"]) if row["涨跌幅"] else 0,
                        "open": float(row["今开"]) if row["今开"] else 0,
                        "high": float(row["最高"]) if row["最高"] else 0,
                        "low": float(row["最低"]) if row["最低"] else 0,
                        "pre_close": float(row["昨收"]) if row["昨收"] else 0,
                        "volume": int(row["成交量"]) if row["成交量"] else 0,
                        "amount": float(row["成交额"]) if row["成交额"] else 0,
                        "turnover": float(row["换手率"]) if row["换手率"] else 0
                    }
                    quotes.append(quote)
                except Exception as e:
                    logger.warning(f"解析股票 {row['代码']} 行情失败: {e}")
                    continue
            
            logger.info(f"获取到 {len(quotes)} 条实时行情")
            return quotes
        except Exception as e:
            logger.error(f"获取实时行情失败: {e}")
            return []
    
    @staticmethod
    def get_stock_history(code: str, start_date: str = None, end_date: str = None, 
                          adjust: str = "qfq") -> pd.DataFrame:
        """
        获取股票历史数据
        
        Args:
            code: 股票代码（如 000001）
            start_date: 开始日期（如 20230101）
            end_date: 结束日期（如 20231231）
            adjust: 复权类型（qfq-前复权，hfq-后复权，None-不复权）
        
        Returns:
            DataFrame 包含开高低收量等数据
        """
        try:
            # 默认获取最近一年的数据
            if not start_date:
                start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            
            # 使用 akshare 获取数据
            df = ak.stock_zh_a_hist(
                symbol=code,
                period="daily",
                start_date=start_date,
                end_date=end_date,
                adjust=adjust
            )
            
            if df.empty:
                logger.warning(f"股票 {code} 没有历史数据")
                return pd.DataFrame()
            
            # 标准化列名
            df = df.rename(columns={
                "日期": "date",
                "开盘": "open",
                "收盘": "close",
                "最高": "high",
                "最低": "low",
                "成交量": "volume",
                "成交额": "amount",
                "换手率": "turnover"
            })
            
            # 添加股票代码
            df["code"] = code
            
            logger.info(f"获取股票 {code} 历史数据 {len(df)} 条")
            return df
        except Exception as e:
            logger.error(f"获取股票 {code} 历史数据失败: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def get_stock_daily_for_db(code: str, days: int = 365) -> List[Dict]:
        """
        获取股票日线数据（用于存入数据库）
        
        Args:
            code: 股票代码
            days: 获取最近多少天的数据
        
        Returns:
            List[Dict] 日线数据列表
        """
        df = DataCollector.get_stock_history(code)
        if df.empty:
            return []
        
        # 转换为字典列表
        daily_list = []
        for _, row in df.iterrows():
            daily = {
                "code": row["code"],
                "date": row["date"] if isinstance(row["date"], date) else datetime.strptime(row["date"], "%Y-%m-%d").date(),
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"]),
                "volume": int(row["volume"]),
                "amount": float(row["amount"]),
                "turnover": float(row["turnover"]) if "turnover" in row else 0
            }
            daily_list.append(daily)
        
        return daily_list
    
    @staticmethod
    def get_sector_data() -> Dict[str, List[str]]:
        """获取板块数据（板块 -> 股票列表）"""
        try:
            df = ak.stock_board_industry_name_em()
            sectors = {}
            for _, row in df.iterrows():
                sector_name = row["板块名称"]
                # 获取板块成分股
                try:
                    stocks_df = ak.stock_board_industry_cons_em(symbol=sector_name)
                    sectors[sector_name] = stocks_df["代码"].tolist()
                except:
                    continue
            logger.info(f"获取到 {len(sectors)} 个板块")
            return sectors
        except Exception as e:
            logger.error(f"获取板块数据失败: {e}")
            return {}
    
    @staticmethod
    def get_fund_flow() -> pd.DataFrame:
        """获取个股资金流向"""
        try:
            df = ak.stock_individual_fund_flow_rank(indicator="今日")
            logger.info(f"获取到 {len(df)} 条资金流向数据")
            return df
        except Exception as e:
            logger.error(f"获取资金流向失败: {e}")
            return pd.DataFrame()
