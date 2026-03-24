#!/bin/bash
# 重启 PinchTab server，把日志重定向到文件
# 注意：会停止所有正在运行的实例

PINCHTAB_BIN="/Users/jatsmith/.pinchtab/bin/0.8.1/pinchtab-darwin-amd64"
LOG_FILE="/tmp/pinchtab_server.log"

echo "停止旧的 PinchTab server..."
pkill -f "pinchtab-darwin-amd64 server" 2>/dev/null
sleep 2

echo "启动新的 PinchTab server（日志写入 $LOG_FILE）..."
nohup "$PINCHTAB_BIN" server > "$LOG_FILE" 2>&1 &

echo "等待启动..."
sleep 3

# 验证是否启动成功
if curl -s http://localhost:9867/health > /dev/null 2>&1; then
    echo "✅ PinchTab server 已启动，日志在 $LOG_FILE"
else
    echo "❌ 启动失败，查看日志: $LOG_FILE"
fi
