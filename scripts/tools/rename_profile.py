#!/usr/bin/env python3
"""
重命名 PinchTab Profile
将 douyin_uploader 重命名为实际的抖音账号名称
"""

import requests
import sys


def rename_profile(old_name: str, new_name: str):
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    print("\n" + "="*70)
    print("重命名 Profile")
    print("="*70)
    
    # 获取所有 profiles
    response = session.get(f"{base_url}/profiles")
    if response.status_code != 200:
        print("❌ 无法获取 profile 列表")
        return False
    
    profiles = response.json()
    
    # 查找要重命名的 profile
    target_profile = None
    for prof in profiles:
        if prof.get("name") == old_name:
            target_profile = prof
            break
    
    if not target_profile:
        print(f"❌ 未找到 profile: {old_name}")
        return False
    
    profile_id = target_profile["id"]
    size_mb = target_profile.get("sizeMB", 0)
    
    print(f"\n📋 当前信息:")
    print(f"   Profile ID: {profile_id}")
    print(f"   当前名称: {old_name}")
    print(f"   大小: {size_mb:.1f} MB")
    print(f"\n➡️  新名称: {new_name}")
    
    # 确认
    confirm = input(f"\n确认重命名？(y/N): ")
    if confirm.lower() != 'y':
        print("❌ 取消重命名")
        return False
    
    # 重命名 profile
    try:
        response = session.patch(
            f"{base_url}/profiles/{profile_id}",
            json={"name": new_name},
            timeout=10
        )
        
        if response.status_code == 200:
            print(f"\n✅ 重命名成功！")
            print(f"   {old_name} → {new_name}")
            return True
        else:
            print(f"\n❌ 重命名失败: HTTP {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"\n❌ 重命名异常: {e}")
        return False


def main():
    if len(sys.argv) < 2:
        print("\n用法:")
        print("  python3 rename_profile.py <抖音账号名称>")
        print("\n示例:")
        print("  python3 rename_profile.py 张三")
        print("  python3 rename_profile.py 我的抖音号")
        print("\n说明:")
        print("  将 douyin_uploader 重命名为 douyin_<账号名称>")
        return
    
    account_name = sys.argv[1]
    new_profile_name = f"douyin_{account_name}"
    
    success = rename_profile("douyin_uploader", new_profile_name)
    
    if success:
        print("\n" + "="*70)
        print("✅ 完成！")
        print("="*70)
        print(f"\n现在可以使用新名称:")
        print(f"  python3 cli.py chat 钢铁猫 --account {account_name}")
        print(f"  python3 cli.py upload video.mp4 --account {account_name}")
        print("\n或者修改代码中的默认账号名称")
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
