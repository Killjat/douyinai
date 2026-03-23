#!/usr/bin/env python3
"""
获取关注和粉丝列表示例
"""

import sys
sys.path.insert(0, '.')

from src.services.account_service import AccountService

def main():
    # 创建服务
    service = AccountService()
    
    # 连接到实例
    print("连接到浏览器实例...")
    success = service.connect(profile_name="douyin_cyberstroll跨境电商", headless=False)
    
    if not success:
        print("连接失败")
        return
    
    # 获取关注列表
    print("\n" + "="*70)
    following_result = service.get_following_list(max_count=10)
    
    if following_result.get("success"):
        print(f"\n关注列表（共 {following_result['count']} 人）:")
        for i, user in enumerate(following_result['users'], 1):
            print(f"{i}. {user['nickname']}")
            if user.get('douyin_id'):
                print(f"   抖音号: {user['douyin_id']}")
    
    # 获取粉丝列表
    print("\n" + "="*70)
    followers_result = service.get_followers_list(max_count=10)
    
    if followers_result.get("success"):
        print(f"\n粉丝列表（共 {followers_result['count']} 人）:")
        for i, user in enumerate(followers_result['users'], 1):
            print(f"{i}. {user['nickname']}")
            if user.get('douyin_id'):
                print(f"   抖音号: {user['douyin_id']}")

if __name__ == "__main__":
    main()
