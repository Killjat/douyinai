#!/bin/bash
# 检查测试结果

echo "检查进程状态..."
if ps -p 51157 > /dev/null 2>&1; then
    echo "✅ 进程 51157 仍在运行"
else
    echo "❌ 进程 51157 已结束"
fi

echo ""
echo "最新的会话文件:"
ls -lt data/sessions/*.json 2>/dev/null | head -3

echo ""
echo "日志文件:"
if [ -f test_new_run.log ]; then
    echo "大小: $(ls -lh test_new_run.log | awk '{print $5}')"
    echo "内容:"
    cat test_new_run.log | head -100
else
    echo "日志文件不存在"
fi
