# A股量化信号平台 - 后端

## 功能特性

- ✅ 实时行情数据采集
- ✅ 技术指标计算（MA、MACD、RSI、KDJ、布林带）
- ✅ 选股推荐（短线1-2周）
- ✅ 买卖信号生成
- ✅ 策略回测
- ✅ 自选股管理
- ✅ 定时任务调度

## 技术栈

- **框架**: FastAPI
- **数据库**: SQLite + SQLAlchemy
- **数据源**: akshare
- **定时任务**: APScheduler

## 安装依赖

```bash
pip install -r requirements.txt
```

## 启动服务

```bash
python run.py
```

服务启动后访问：
- API 文档: http://localhost:8000/docs
- API 路径: http://localhost:8000/api

## API 接口

### 股票相关
- `GET /api/stocks/list` - 获取股票列表
- `GET /api/stocks/{code}` - 获取股票信息
- `GET /api/stocks/realtime/all` - 获取所有实时行情
- `GET /api/stocks/realtime/{code}` - 获取单只股票实时行情
- `GET /api/stocks/{code}/daily` - 获取日线数据
- `GET /api/stocks/{code}/indicators` - 获取技术指标
- `GET /api/stocks/{code}/detail` - 获取股票详情

### 信号相关
- `GET /api/signals/today` - 获取今日信号
- `GET /api/signals/stock/{code}` - 获取股票信号历史
- `POST /api/signals/generate` - 生成信号
- `PUT /api/signals/{id}/read` - 标记信号已读

### 推荐相关
- `GET /api/recommendations/today` - 获取今日推荐
- `POST /api/recommendations/refresh` - 刷新推荐
- `POST /api/recommendations/scan` - 扫描股票（预览）

### 用户相关
- `GET /api/user/stocks` - 获取自选股
- `POST /api/user/stocks` - 添加自选股
- `DELETE /api/user/stocks/{code}` - 删除自选股
- `GET /api/user/settings` - 获取用户设置
- `PUT /api/user/settings` - 更新用户设置

### 回测相关
- `POST /api/backtest` - 运行策略回测

## 定时任务

- **实时行情更新**: 交易时间每分钟更新
- **推荐股票更新**: 每天 9:00 更新
- **信号生成**: 交易时间每 5 分钟生成

## 配置

编辑 `config.py` 文件进行配置：

- 数据库路径
- 数据更新间隔
- 技术指标参数
- 推荐股票数量
- 通知设置
