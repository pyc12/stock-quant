# A股量化信号平台

一个移动端友好的A股量化信号平台，提供实时策略信号生成和股票推荐功能。

## 功能特性

- ✅ **实时策略信号生成** - 基于技术指标（MA、MACD、RSI、KDJ等）自动生成买卖信号
- ✅ **股票推荐** - 扫描全市场，筛选短线潜力股（1-2周持仓周期）
- ✅ **实时监控** - 实时行情更新，自选股管理
- ✅ **策略回测** - 历史数据回测，验证策略有效性
- ✅ **移动端优先** - 响应式设计，完美适配手机浏览器

## 技术栈

### 后端
- Python 3.9+
- FastAPI - 高性能异步框架
- SQLite - 轻量级数据库
- akshare - A股数据源
- APScheduler - 定时任务调度

### 前端
- Vue 3 - 渐进式框架
- Vant 4 - 移动端 UI 组件库
- ECharts - 图表库
- Vite - 构建工具

## 快速开始

### 环境要求
- Python 3.9+
- Node.js 18+

### 后端启动

```bash
# 进入后端目录
cd stock-quant-backend

# 安装依赖
pip install -r requirements.txt

# 启动服务
python run.py
```

后端服务将在 http://localhost:8000 启动

### 前端启动

```bash
# 进入前端目录
cd stock-quant-frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将在 http://localhost:3000 启动

### 访问应用

在浏览器中打开 http://localhost:3000 即可访问应用。

## 项目结构

```
stock-quant-backend/          # 后端项目
├── app/
│   ├── api/                  # API 路由
│   ├── services/             # 业务逻辑
│   ├── utils/                # 工具函数
│   ├── models.py             # 数据模型
│   ├── schemas.py            # Pydantic 模型
│   ├── crud.py               # 数据库操作
│   ├── database.py           # 数据库连接
│   ├── main.py               # FastAPI 入口
│   └── scheduler.py          # 定时任务
├── data/                     # 数据存储
├── config.py                 # 配置文件
├── requirements.txt          # 依赖列表
└── run.py                    # 启动脚本

stock-quant-frontend/         # 前端项目
├── src/
│   ├── api/                  # API 请求
│   ├── views/                # 页面组件
│   ├── router/               # 路由配置
│   ├── utils/                # 工具函数
│   ├── assets/               # 静态资源
│   ├── App.vue               # 根组件
│   └── main.js               # 入口文件
├── index.html                # HTML 模板
├── vite.config.js            # Vite 配置
└── package.json              # 依赖配置
```

## API 文档

启动后端服务后，访问 http://localhost:8000/docs 查看自动生成的 API 文档。

## 主要功能说明

### 1. 股票推荐
系统每日扫描全市场，根据以下条件筛选推荐股票：
- 趋势向上（均线多头排列）
- 量价配合良好
- 资金关注度高
- 技术形态佳

### 2. 买卖信号
基于多种技术指标生成信号：
- **均线信号** - MA 金叉/死叉
- **MACD 信号** - MACD 金叉/死叉
- **RSI 信号** - 超买/超卖
- **KDJ 信号** - KDJ 金叉/死叉
- **布林带信号** - 触及上下轨

### 3. 策略回测
支持以下策略回测：
- 均线交叉策略
- MACD 策略
- RSI 策略
- KDJ 策略

## 配置说明

### 环境变量（可选）

创建 `.env` 文件配置通知推送：

```env
# 钉钉机器人
DINGTALK_WEBHOOK=https://oapi.dingtalk.com/robot/send?access_token=xxx

# 企业微信机器人
WECOM_WEBHOOK=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx

# Server酱
SERVERCHAN_KEY=SCTxxx
```

## 注意事项

1. **数据延迟** - 免费数据源可能有 15-30 分钟延迟
2. **仅供参考** - 所有信号仅供参考，不构成投资建议
3. **风险提示** - 股市有风险，投资需谨慎

## 许可证

MIT License

## 作者

AutoClaw
