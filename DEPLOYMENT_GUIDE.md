# A股量化信号平台 - 部署指南

## 部署方案（免费）

为了让你可以用手机流量访问，我们需要将项目部署到云平台上。

**推荐方案：**
- **后端**：Railway（免费 $5/月额度）或 Render（完全免费）
- **前端**：Vercel（完全免费）或 Netlify（完全免费）

部署后你会获得：
- 后端地址：`https://你的项目名.railway.app`
- 前端地址：`https://你的项目名.vercel.app`

---

## 方案一：Railway + Vercel（推荐）

### 第一步：准备 GitHub 账号

1. 如果没有 GitHub 账号，去 https://github.com 注册一个
2. 创建一个新的仓库，比如叫 `stock-quant`

### 第二步：上传代码到 GitHub

```bash
# 在项目根目录执行
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/你的用户名/stock-quant.git
git push -u origin main
```

### 第三步：部署后端到 Railway

1. 访问 https://railway.app
2. 点击 "Start a New Project"
3. 选择 "Deploy from GitHub repo"
4. 授权 GitHub，选择你的仓库
5. 选择 `stock-quant-backend` 目录
6. Railway 会自动检测 Python 项目并部署
7. 部署完成后，点击 "Settings" -> "Generate Domain" 获得公网地址

**后端地址示例**：`https://stock-quant-backend-production.up.railway.app`

### 第四步：部署前端到 Vercel

1. 访问 https://vercel.com
2. 点击 "Add New..." -> "Project"
3. 选择你的 GitHub 仓库
4. Root Directory 选择 `stock-quant-frontend`
5. 点击 "Deploy"
6. 部署完成后获得公网地址

**前端地址示例**：`https://stock-quant.vercel.app`

### 第五步：配置前端连接后端

修改 `stock-quant-frontend/vercel.json`，将 `你的后端地址` 替换为 Railway 给你的地址：

```json
{
  "rewrites": [
    {
      "source": "/api/:path*",
      "destination": "https://你的实际后端地址.railway.app/api/:path*"
    }
  ]
}
```

然后重新推送代码，Vercel 会自动重新部署。

---

## 方案二：Render + Netlify（完全免费）

### 第一步：部署后端到 Render

1. 访问 https://render.com
2. 注册账号并登录
3. 点击 "New" -> "Web Service"
4. 连接你的 GitHub 仓库
5. Root Directory 填写 `stock-quant-backend`
6. Build Command: `pip install -r requirements.txt`
7. Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
8. 选择 "Free" 计划
9. 点击 "Deploy Web Service"

### 第二步：部署前端到 Netlify

1. 访问 https://netlify.com
2. 注册账号并登录
3. 点击 "Add new site" -> "Import an existing project"
4. 连接你的 GitHub 仓库
5. Base directory 填写 `stock-quant-frontend`
6. Build command: `npm run build`
7. Publish directory: `dist`
8. 点击 "Deploy site"

---

## 方案三：使用国内云服务器（需要付费）

如果你有阿里云、腾讯云等服务器：

### 1. 购买服务器
- 推荐：阿里云 ECS 或腾讯云 CVM
- 配置：1核2G 即可，约 50-100 元/月
- 系统：Ubuntu 20.04 或 CentOS 7

### 2. 连接服务器

```bash
ssh root@你的服务器IP
```

### 3. 安装环境

```bash
# 安装 Python
apt update
apt install python3 python3-pip -y

# 安装 Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
apt install nodejs -y

# 安装 PM2（进程管理）
npm install -g pm2
```

### 4. 上传代码

```bash
# 在本地执行
scp -r stock-quant-backend root@你的服务器IP:/root/
scp -r stock-quant-frontend root@你的服务器IP:/root/
```

### 5. 启动后端

```bash
cd /root/stock-quant-backend
pip3 install -r requirements.txt
pm2 start "python3 run.py" --name backend
```

### 6. 构建并启动前端

```bash
cd /root/stock-quant-frontend
npm install
npm run build
pm2 start "npx serve -s dist -l 3000" --name frontend
```

### 7. 配置 Nginx（可选）

```bash
apt install nginx -y
```

编辑 `/etc/nginx/sites-available/default`：

```nginx
server {
    listen 80;
    server_name 你的域名或IP;

    location / {
        proxy_pass http://localhost:3000;
    }

    location /api {
        proxy_pass http://localhost:8000;
    }
}
```

重启 Nginx：
```bash
systemctl restart nginx
```

---

## 方案四：使用 ngrok（临时访问）

如果你只是想临时测试，可以使用 ngrok：

### 1. 启动本地服务

```bash
# 终端1：启动后端
cd stock-quant-backend
pip install -r requirements.txt
python run.py

# 终端2：启动前端
cd stock-quant-frontend
npm install
npm run dev
```

### 2. 使用 ngrok 暴露到公网

```bash
# 安装 ngrok
# 访问 https://ngrok.com 注册并下载

# 暴露前端
ngrok http 3000

# 暴露后端（新终端）
ngrok http 8000
```

ngrok 会给你一个临时网址，比如 `https://abc123.ngrok.io`

---

## 推荐方案总结

| 方案 | 费用 | 稳定性 | 难度 | 推荐指数 |
|------|------|--------|------|----------|
| Railway + Vercel | 免费 | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| Render + Netlify | 免费 | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
| 国内云服务器 | 50-100元/月 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| ngrok | 免费 | ⭐⭐ | ⭐ | ⭐⭐ |

**我最推荐 Railway + Vercel**，因为：
1. 完全免费
2. 部署简单
3. 稳定性好
4. 自动 HTTPS
5. 支持自定义域名

---

## 部署后访问

部署完成后，你会获得一个类似这样的网址：
- `https://stock-quant.vercel.app`

用手机流量打开这个网址，就可以使用 A股量化信号平台了！

---

## 需要帮助？

如果你在部署过程中遇到问题，可以：
1. 查看各平台的官方文档
2. 或者告诉我具体的问题，我帮你解决

祝你部署顺利！🚀
