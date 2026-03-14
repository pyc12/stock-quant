# A股量化信号平台 - 启动指南

## 环境要求

在运行项目之前，请确保你的电脑已安装：

1. **Python 3.9+** - [下载地址](https://www.python.org/downloads/)
2. **Node.js 18+** - [下载地址](https://nodejs.org/)

### 验证环境

打开命令行（CMD 或 PowerShell），运行以下命令验证：

```bash
# 检查 Python
python --version
# 应显示：Python 3.x.x

# 检查 pip
pip --version
# 应显示：pip x.x.x from ...

# 检查 Node.js
node --version
# 应显示：v18.x.x 或更高

# 检查 npm
npm --version
# 应显示：9.x.x 或更高
```

## 启动步骤

### 方式一：使用启动脚本（推荐）

**Windows 用户：**
1. 双击运行 `start.bat`
2. 等待依赖安装完成
3. 浏览器会自动打开 http://localhost:3000

**Linux/Mac 用户：**
```bash
chmod +x start.sh
./start.sh
```

### 方式二：手动启动

#### 第一步：启动后端

```bash
# 1. 进入后端目录
cd stock-quant-backend

# 2. 创建虚拟环境（可选，推荐）
python -m venv venv

# Windows 激活虚拟环境
venv\Scripts\activate

# Linux/Mac 激活虚拟环境
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 启动后端服务
python run.py
```

后端启动成功后，你会看到：
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

#### 第二步：启动前端

**新开一个命令行窗口**，运行：

```bash
# 1. 进入前端目录
cd stock-quant-frontend

# 2. 安装依赖
npm install

# 3. 启动前端服务
npm run dev
```

前端启动成功后，你会看到：
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: http://192.168.x.x:3000/
```

## 访问应用

- **前端应用**: http://localhost:3000
- **后端 API**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs

## 常见问题

### 1. pip 安装依赖失败

尝试使用国内镜像：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. npm 安装依赖失败

尝试使用国内镜像：
```bash
npm install --registry=https://registry.npmmirror.com
```

### 3. 端口被占用

如果 8000 或 3000 端口被占用，可以修改配置：

**后端端口**：修改 `stock-quant-backend/run.py` 中的 `port=8000`

**前端端口**：修改 `stock-quant-frontend/vite.config.js` 中的 `port: 3000`

### 4. 数据获取失败

首次运行时，系统会自动获取股票数据。如果失败，请检查网络连接。

### 5. 手机访问

确保手机和电脑在同一个局域网内，然后：
1. 查看电脑 IP 地址（`ipconfig` 或 `ifconfig`）
2. 在手机浏览器中访问 `http://你的IP:3000`

## 功能说明

### 首页 - 推荐股票
- 显示今日推荐的 TOP 10 股票
- 点击"重新扫描全市场"可以刷新推荐

### 自选股
- 点击右上角"+"添加自选股
- 左滑可以删除自选股
- 点击股票可以查看详情

### 信号中心
- 显示今日所有买卖信号
- 点击"生成最新信号"可以为自选股生成信号

### 策略回测
- 选择股票代码、策略类型、日期范围
- 点击"开始回测"查看策略表现

### 我的
- 配置通知设置
- 调整策略参数

## 技术支持

如有问题，请查看：
- 项目 README.md
- API 文档：http://localhost:8000/docs
- 或联系开发者

---

祝你使用愉快！📈
