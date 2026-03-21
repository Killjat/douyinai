#!/usr/bin/env python3
"""
删除剩余的临时 profiles
"""

import requests
import time


def delete_profiles():
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    # 要删除的 profile 名称列表
    profiles_to_delete = [
        "douyin_uploader_1774083901",
        "douyin_uploader_1774084150",
        "douyin_uploader_1774084525",
        "douyin_uploader_1774085023",
        "douyin_uploader_1774098270",
        "douyin_uploader_net_01",
        "douyin_uploader_net_02",
        "douyin_uploader_run_01",
        "douyin_uploader_run_02",
        "douyin_uploader_run_03",
        "douyin_user",
        "douyin_visible",
        "instance_1773826680",
        "instance_1773850976",
        "search_test",
        "test_headed",
        "upload_test",
    ]
    
    print("\n" + "="*70)
    print(f"删除 {len(profiles_to_delete)} 个临时 profiles")
    print("="*70)
    
    # 获取所有 profiles
    response = session.get(f"{base_url}/profiles")
    if response.status_code != 200:
        print("❌ 无法获取 profile 列表")
        return
    
    all_profiles = response.json()
    
    deleted = 0
    failed = 0
    
    for profile_name in profiles_to_delete:
        # 查找 profile ID
        profile_id = None
        for prof in all_profiles:
            if prof.get("name") == profile_name:
                profile_id = prof.get("id")
                break
        
        if not profile_id:
            print(f"   ⚠️  未找到: {profile_name}")
            continue
        
        try:
            print(f"   🗑️  删除: {profile_name} ({profile_id})...", end=" ", flush=True)
            response = session.delete(f"{base_url}/profiles/{profile_id}", timeout=30)
            
            if response.status_code in [200, 204]:
                print("✅")
                deleted += 1
            else:
                print(f"❌ HTTP {response.status_code}")
                failed += 1
        except Exception as e:
            print(f"❌ {e}")
            failed += 1
        
        time.sleep(1)  # 等待删除完成
    
    print("\n" + "="*70)
    print(f"✅ 完成！")
    print(f"   删除成功: {deleted}")
    print(f"   删除失败: {failed}")
    print("="*70)


if __name__ == "__main__":
    delete_profiles()
