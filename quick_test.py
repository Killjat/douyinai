#!/usr/bin/env python3
"""
快速测试三个功能
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.services.account_service import AccountService

def test_following():
    print("\n" + "="*70)
    print("测试 1: 获取关注列表")
    print("="*70)
    service = AccountService()

    try:
        if not service.connect(profile_name="cyberstroll跨境电商", headless=False):
            print("❌ 连接失败")
            return False

        result = service.get_following_with_live_status(max_count=5)
        print(f"\n结果: success={result.get('success')}, count={result.get('count')}")
        return result.get("success")
    finally:
        service.pinchtab.cleanup()

def test_followers():
    print("\n" + "="*70)
    print("测试 2: 获取粉丝列表")
    print("="*70)
    service = AccountService()

    try:
        if not service.connect(profile_name="cyberstroll跨境电商", headless=False):
            print("❌ 连接失败")
            return False

        result = service.get_followers_detailed(max_count=5)
        print(f"\n结果: success={result.get('success')}, count={result.get('count')}")
        return result.get("success")
    finally:
        service.pinchtab.cleanup()

def test_works():
    print("\n" + "="*70)
    print("测试 3: 获取作品分析")
    print("="*70)
    service = AccountService()

    try:
        if not service.connect(profile_name="cyberstroll跨境电商", headless=False):
            print("❌ 连接失败")
            return False

        result = service.get_works_analytics(max_count=5)
        print(f"\n结果: success={result.get('success')}, count={result.get('count')}")
        return result.get("success")
    finally:
        service.pinchtab.cleanup()

if __name__ == "__main__":
    results = []

    results.append(("关注列表", test_following()))
    results.append(("粉丝列表", test_followers()))
    results.append(("作品分析", test_works()))

    print("\n" + "="*70)
    print("测试汇总")
    print("="*70)
    for name, success in results:
        status = "✅ 成功" if success else "❌ 失败"
        print(f"{name}: {status}")
