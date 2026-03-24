#!/usr/bin/env python3
"""使用修复后的代码运行测试"""
import sys
import os

# 确保加载最新的代码
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 清除所有已导入的模块
for module_name in list(sys.modules.keys()):
    if 'ai_automation_platform' in module_name or 'src' in module_name:
        del sys.modules[module_name]

print("=" * 70)
print("使用修复后的代码运行测试")
print("=" * 70)
print()

# 导入并验证修复
from src.core.action_executor import ActionExecutor
import inspect

# 检查修复是否生效
source = inspect.getsource(ActionExecutor._extract_user_list)
if 'js_script % (max_count, max_count)' in source:
    print("✅ 修复已生效: 使用 (max_count, max_count)")
elif 'js_script % max_count' in source:
    print("❌ 错误: 仍在使用旧的 max_count 参数")
    sys.exit(1)
else:
    print("⚠️  警告: 无法确定格式化方式")

print()

# 运行CLI命令
print("=" * 70)
print("开始执行任务...")
print("=" * 70)

import subprocess
result = subprocess.run([
    sys.executable, 'cli.py',
    'account', 'following',
    '--account', 'cyberstroll跨境电商'
], cwd=os.getcwd(), capture_output=False)

sys.exit(result.returncode)
