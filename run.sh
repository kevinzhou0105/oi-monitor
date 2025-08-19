#!/bin/bash

# 设置错误时退出
set -e

echo "🚀 启动加密货币异常信号监控系统..."

# 创建必要的目录
mkdir -p data templates

# 在后台启动Gunicorn Web服务器
echo "🌐 启动Web服务器..."
gunicorn --bind 0.0.0.0:8080 \
         --worker-class eventlet \
         --workers 1 \
         --timeout 120 \
         --keep-alive 2 \
         --max-requests 1000 \
         --max-requests-jitter 100 \
         server:app &

# 保存Gunicorn进程ID
GUNICORN_PID=$!

echo "✅ Web服务器已启动 (PID: $GUNICORN_PID)"

# 等待几秒让Web服务器完全启动
sleep 3

# 在前台启动后台监控任务
echo "📊 启动后台监控任务..."
python3 main.py

# 如果main.py退出，也停止Gunicorn
echo "🛑 停止Web服务器..."
kill $GUNICORN_PID

echo "👋 系统已停止"
