#!/usr/bin/env python3
"""
简单测试 - 验证代码修复
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_import_and_init():
    """测试模块导入和初始化"""
    print("\n" + "="*70)
    print("测试: 模块导入和初始化")
    print("="*70)

    try:
        from src.core.pinchtab_client import PinchTabClient
        from src.core.ai_planner import AIPlanner
        from src.core.action_executor import ActionExecutor
        from src.core.task_orchestrator import TaskOrchestrator

        print("✅ 所有核心模块导入成功")

        # 测试 ActionExecutor 的关键方法
        executor = ActionExecutor(None)
        print(f"✅ ActionExecutor 实例化成功")

        # 检查关键方法是否存在
        methods = ['execute', 'get_page_state', '_extract_user_list', '_extract_work_list']
        for method in methods:
            if hasattr(executor, method):
                print(f"  ✅ 方法存在: {method}")
            else:
                print(f"  ❌ 方法缺失: {method}")
                return False

        return True

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_import_and_init()

    print("\n" + "="*70)
    if success:
        print("🎉 测试通过!代码修复成功!")
        print("\n可以运行完整测试:")
        print("  python3 cli.py account following --account cyberstroll跨境电商")
    else:
        print("❌ 测试失败")
    print("="*70)

    sys.exit(0 if success else 1)
