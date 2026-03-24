#!/usr/bin/env python3
"""快速验证 AI Planner 是否能正常工作"""

import sys
import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 70)
print("快速验证 AI Planner")
print("=" * 70)

# 1. 测试 AI Planner
print("\n1. 测试 AI Planner...")
try:
    from src.core.ai_planner import AIPlanner

    planner = AIPlanner()
    planner.set_task_goal("测试任务")

    # 模拟页面状态
    page_state = {
        "url": "https://www.douyin.com/user/self",
        "title": "我的主页",
        "text": "关注8 粉丝2 作品4",
        "elements": [
            {"ref": "123", "role": "button", "name": "关注"}
        ]
    }

    action = planner.plan_next_action(page_state)
    print(f"   ✅ AI Planner 正常工作")
    print(f"   决策: {action.get('action')}")
    print(f"   思考: {action.get('thought', 'N/A')}")
except Exception as e:
    print(f"   ❌ AI Planner 失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 2. 测试 ActionExecutor
print("\n2. 测试 ActionExecutor...")
try:
    from src.core.action_executor import ActionExecutor
    from src.core import PinchTabClient

    pinchtab = PinchTabClient()
    executor = ActionExecutor(pinchtab)

    print(f"   ✅ ActionExecutor 创建成功")
except Exception as e:
    print(f"   ❌ ActionExecutor 失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 3. 测试 TaskOrchestrator
print("\n3. 测试 TaskOrchestrator...")
try:
    from src.core.task_orchestrator import TaskOrchestrator

    orchestrator = TaskOrchestrator(planner, executor)

    print(f"   ✅ TaskOrchestrator 创建成功")
except Exception as e:
    print(f"   ❌ TaskOrchestrator 失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 4. 测试 AccountServiceV2
print("\n4. 测试 AccountServiceV2...")
try:
    from src.services.account_service_v2 import AccountServiceV2

    service = AccountServiceV2()

    print(f"   ✅ AccountServiceV2 创建成功")
except Exception as e:
    print(f"   ❌ AccountServiceV2 失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 70)
print("✅ 所有组件验证通过！")
print("=" * 70)
print("\n现在可以运行实际测试:")
print("  python3 cli.py account following --account cyberstroll跨境电商")
print("  python3 cli.py account followers --account cyberstroll跨境电商")
print("  python3 cli.py account works --account cyberstroll跨境电商")
