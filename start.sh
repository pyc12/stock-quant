#!/bin/bash

echo "===================================="
echo "A股量化信号平台 - 启动脚本"
echo "===================================="
echo

echo "[1/4] 检查环境..."
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未找到 Python，请先安装 Python 3.9+"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "[错误] 未找到 Node.js，请先安装 Node.js 16+"
    exit 1
fi

echo "[OK] Python 和 Node.js 已安装"
echo

echo "[2/4] 安装后端依赖..."
cd stock-quant-backend
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[错误] 后端依赖安装失败"
    exit 1
fi
echo "[OK] 后端依赖安装完成"
echo

echo "[3/4] 安装前端依赖..."
cd ../stock-quant-frontend
npm install
if [ $? -ne 0 ]; then
    echo "[错误] 前端依赖安装失败"
    exit 1
fi
echo "[OK] 前端依赖安装完成"
cd ..
echo

echo "[4/4] 启动服务..."
echo
echo "启动后端服务（端口 8000）..."
osascript -e 'tell application "Terminal" to do script "cd \"'$(pwd)'/stock-quant-backend\" && python3 run.py"'

sleep 3

echo "启动前端服务（端口 3000）..."
osascript -e 'tell application "Terminal" to do script "cd \"'$(pwd)'/stock-quant-frontend\" && npm run dev"'

echo
echo "===================================="
echo "启动完成！"
echo "===================================="
echo
echo "后端服务: http://localhost:8000"
echo "API 文档: http://localhost:8000/docs"
echo "前端服务: http://localhost:3000"
echo
echo "首次使用请访问前端服务地址"
echo "===================================="
