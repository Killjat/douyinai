#!/usr/bin/env python3
"""
清理 PinchTab Profiles
删除临时和测试 profile，只保留主要的账号 profile
"""

import requests
import time


def cleanup_profiles():
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    print("\n" + "="*70)
    print("清理 PinchTab Profiles")
    print("="*70)
    
    # 获取所有 profiles
    response = session.get(f"{base_url}/profiles")
    if response.status_code != 200:
        print("❌ 无法获取 profile 列表")
        return
    
    profiles = response.json()
    print(f"\n📊 当前 profile 总数: {len(profiles)}")
    
    # 需要保留的 profile（根据实际使用情况调整）
    keep_profiles = [
        "default",           # 系统默认
        "douyin_uploader",   # 主账号（如果有登录状态）
    ]
    
    # 分类 profiles
    to_delete = []
    to_keep = []
    
    for prof in profiles:
        profile_name = prof.get("name", "")
        profile_id = prof.get("id", "")
        size_mb = prof.get("sizeMB", 0)
        
        # 判断是否保留
        should_keep = False
        
        # 1. 在保留列表中
        if profile_name in keep_profiles:
            should_keep = True
        
        # 2. 临时 profile（带时间戳数字）
        elif any(temp in profile_name for temp in ["_177", "_182", "instance_"]):
            should_keep = False
        
        # 3. 测试 profile
        elif any(test in profile_name.lower() for test in ["test", "run_", "net_", "visible", "browser"]):
            should_keep = False
        
        # 4. 临时直播 profile
        elif "douyin_live_" in profile_name and profile_name != "douyin_live_test":
            should_keep = False
        
        # 5. 其他旧 profile
        elif profile_name in ["douyin_publisher", "douyin_user", "upload_test", "search_test", "direct_live_test"]:
            should_keep = False
        
        if should_keep:
            to_keep.append(prof)
        else:
            to_delete.append(prof)
    
    print(f"\n📌 保留 profile: {len(to_keep)}")
    total_keep_size = 0
    for prof in to_keep:
        size_mb = prof.get("sizeMB", 0)
        total_keep_size += size_mb
        print(f"   ✅ {prof['name']} ({prof['id']}) - {size_mb:.1f} MB")
    print(f"   总大小: {total_keep_size:.1f} MB")
    
    print(f"\n🗑️  删除 profile: {len(to_delete)}")
    total_delete_size = 0
    for prof in to_delete:
        size_mb = prof.get("sizeMB", 0)
        total_delete_size += size_mb
        print(f"   ❌ {prof['name']} ({prof['id']}) - {size_mb:.1f} MB")
    print(f"   总大小: {total_delete_size:.1f} MB")
    
    if not to_delete:
        print("\n✅ 没有需要清理的 profile")
        return
    
    # 确认
    print(f"\n⚠️  将删除 {len(to_delete)} 个 profile，释放 {total_delete_size:.1f} MB 空间")
    confirm = input("确认删除？(y/N): ")
    
    if confirm.lower() != 'y':
        print("❌ 取消删除")
        return
    
    # 删除 profiles
    print("\n🔄 开始删除...")
    deleted = 0
    failed = 0
    
    for prof in to_delete:
        profile_id = prof['id']
        profile_name = prof['name']
        
        try:
            response = session.delete(f"{base_url}/profiles/{profile_id}", timeout=10)
            if response.status_code in [200, 204]:
                print(f"   ✅ 已删除: {profile_name} ({profile_id})")
                deleted += 1
            else:
                print(f"   ❌ 删除失败: {profile_name} ({profile_id}) - HTTP {response.status_code}")
                failed += 1
        except Exception as e:
            print(f"   ❌ 删除异常: {profile_name} ({profile_id}) - {e}")
            failed += 1
        
        time.sleep(0.3)  # 避免请求过快
    
    print("\n" + "="*70)
    print(f"✅ 清理完成！")
    print(f"   删除成功: {deleted}")
    print(f"   删除失败: {failed}")
    print(f"   保留 profile: {len(to_keep)}")
    print(f"   释放空间: {total_delete_size:.1f} MB")
    print("="*70)


if __name__ == "__main__":
    cleanup_profiles()
