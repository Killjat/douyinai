#!/usr/bin/env python3
"""简化的测试脚本"""

import sys
import os
from dotenv import load_dotenv

print("=" * 70)
print("开始诊断测试")
print("=" * 70)

# 1. 检查环境
print("\n1. 检查环境变量...")
load_dotenv(override=True)
api_key = os.getenv("DEEPSEEK_API_KEY")
print(f"   DEEPSEEK_API_KEY: {'✅ 已设置' if api_key else '❌ 未设置'}")

# 2. 检查导入
print("\n2. 检查模块导入...")
try:
    from src.core.ai_planner import AIPlanner
    print("   AIPlanner: ✅")
except Exception as e:
    print(f"   AIPlanner: ❌ {e}")
    sys.exit(1)

try:
    from src.core.action_executor import ActionExecutor
    print("   ActionExecutor: ✅")
except Exception as e:
    print(f"   ActionExecutor: ❌ {e}")
    sys.exit(1)

try:
    from src.core.task_orchestrator import TaskOrchestrator
    print("   TaskOrchestrator: ✅")
except Exception as e:
    print(f"   TaskOrchestrator: ❌ {e}")
    sys.exit(1)

try:
    from src.services.account_service_v2 import AccountServiceV2
    print("   AccountServiceV2: ✅")
except Exception as e:
    print(f"   AccountServiceV2: ❌ {e}")
    sys.exit(1)

# 3. 检查 PinchTab 连接
print("\n3. 检查 PinchTab 连接...")
try:
    from src.core import PinchTabClient
    client = PinchTabClient()
    print("   PinchTab 客户端: ✅")
except Exception as e:
    print(f"   PinchTab 客户端: ❌ {e}")
    print("   请确保 PinchTab 服务正在运行 (http://localhost:9867)")
    sys.exit(1)

# 4. 创建服务实例
print("\n4. 创建服务实例...")
try:
    service = AccountServiceV2()
    print("   AccountServiceV2 实例: ✅")
except Exception as e:
    print(f"   AccountServiceV2 实例: ❌ {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 70)
print("✅ 所有诊断检查通过！")
print("=" * 70)
print("\n现在可以运行完整的测试脚本")
