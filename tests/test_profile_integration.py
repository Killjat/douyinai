#!/usr/bin/env python3
"""
Profile 服务集成测试
测试 Profile 服务是否正确集成到工程体系中
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_imports():
    """测试导入是否正常"""
    print("测试 1: 导入 ProfileService...")

    try:
        from src.services import ProfileService
        print("   ✅ 从 src.services 导入成功")
    except ImportError as e:
        print(f"   ❌ 导入失败: {e}")
        return False

    return True


def test_service_creation():
    """测试服务创建"""
    print("\n测试 2: 创建 ProfileService 实例...")

    try:
        from src.services import ProfileService
        service = ProfileService()
        print(f"   ✅ 实例创建成功")
        print(f"   - Base URL: {service.base_url}")
        print(f"   - DeepSeek API Key: {'已配置' if service.deepseek_api_key else '未配置'}")
        return True
    except Exception as e:
        print(f"   ❌ 创建失败: {e}")
        return False


def test_list_profiles():
    """测试列出 Profile"""
    print("\n测试 3: 列出所有 Profile...")

    try:
        from src.services import ProfileService
        service = ProfileService()
        result = service.list_profiles()

        if result["success"]:
            print(f"   ✅ 获取成功")
            print(f"   - 共有 {result['count']} 个 Profile")
            for profile in result["profiles"][:3]:  # 只显示前3个
                print(f"   - {profile['name']}")
            return True
        else:
            print(f"   ⚠️  获取失败: {result['message']}")
            return False
    except Exception as e:
        print(f"   ❌ 测试失败: {e}")
        return False


def test_cli_imports():
    """测试 CLI 导入"""
    print("\n测试 4: CLI 导入 ProfileService...")

    try:
        import cli
        if hasattr(cli, 'ProfileService'):
            print(f"   ✅ CLI 中 ProfileService 可用")
            return True
        else:
            print(f"   ⚠️  CLI 中 ProfileService 不可用（可能未导入）")
            return False
    except Exception as e:
        print(f"   ❌ 导入失败: {e}")
        return False


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("Profile 服务集成测试")
    print("="*60)

    tests = [
        test_imports,
        test_service_creation,
        test_list_profiles,
        test_cli_imports,
    ]

    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"\n   ❌ 测试异常: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)

    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)

    passed = sum(results)
    total = len(results)

    print(f"\n通过: {passed}/{total}")

    if passed == total:
        print("\n✅ 所有测试通过！Profile 服务已正确集成。")
    else:
        print(f"\n⚠️  有 {total - passed} 个测试失败，请检查配置。")

    print("="*60)

    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
