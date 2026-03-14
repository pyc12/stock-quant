@echo off
echo ====================================
echo A股量化信号平台 - 启动脚本
echo ====================================
echo.

echo [1/4] 检查环境...
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3.9+
    pause
    exit /b 1
)

where node >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未找到 Node.js，请先安装 Node.js 16+
    pause
    exit /b 1
)

echo [OK] Python 和 Node.js 已安装
echo.

echo [2/4] 安装后端依赖...
cd stock-quant-backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [错误] 后端依赖安装失败
    pause
    exit /b 1
)
echo [OK] 后端依赖安装完成
echo.

echo [3/4] 安装前端依赖...
cd ..\stock-quant-frontend
call npm install
if %errorlevel% neq 0 (
    echo [错误] 前端依赖安装失败
    pause
    exit /b 1
)
echo [OK] 前端依赖安装完成
cd ..
echo.

echo [4/4] 启动服务...
echo.
echo 启动后端服务（端口 8000）...
start "后端服务" cmd /k "cd stock-quant-backend && python run.py"
timeout /t 3 /nobreak >nul

echo 启动前端服务（端口 3000）...
start "前端服务" cmd /k "cd stock-quant-frontend && npm run dev"

echo.
echo ====================================
echo 启动完成！
echo ====================================
echo.
echo 后端服务: http://localhost:8000
echo API 文档: http://localhost:8000/docs
echo 前端服务: http://localhost:3000
echo.
echo 首次使用请访问前端服务地址
echo ====================================
pause
