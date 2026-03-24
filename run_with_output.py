#!/usr/bin/env python3
"""
直接运行测试并捕获输出
"""
import subprocess
import sys

print("开始测试...")
print("="*70)

# 运行命令
process = subprocess.Popen(
    ["python3", "cli.py", "account", "following", "--account", "cyberstroll跨境电商"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    bufsize=1,  # 行缓冲
    universal_newlines=True
)

print("实时输出:")
print("-"*70)

# 实时读取输出
for line in process.stdout:
    print(line, end='')
    sys.stdout.flush()  # 强制刷新

print("-"*70)
print("\n测试完成")

# 等待进程结束
return_code = process.wait()
print(f"退出码: {return_code}")
