#!/bin/bash
# 后台运行测试并将输出保存到日志文件

LOG_FILE="test_output_$(date +%Y%m%d_%H%M%S).log"

echo "开始运行测试..."
echo "日志将保存到: $LOG_FILE"

python3 cli.py account following --account cyberstroll跨境电商 > "$LOG_FILE" 2>&1 &
PID=$!

echo "测试已在后台运行 (PID: $PID)"
echo "使用以下命令查看实时日志:"
echo "  tail -f $LOG_FILE"
echo ""
echo "使用以下命令检查进程状态:"
echo "  ps -p $PID"
echo ""
echo "等待测试完成..."

# 等待进程结束
wait $PID
EXIT_CODE=$?

echo ""
echo "测试完成!"
echo "退出码: $EXIT_CODE"
echo ""
echo "查看完整日志:"
echo "  cat $LOG_FILE"
echo ""

exit $EXIT_CODE
