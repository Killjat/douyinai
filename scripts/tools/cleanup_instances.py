#!/usr/bin/env python3
"""
清理 PinchTab 实例
关闭所有临时和测试实例，只保留主要的 profile
"""

import requests
import time


def cleanup_instances():
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    print("\n" + "="*70)
    print("清理 PinchTab 实例")
    print("="*70)
    
    # 获取所有实例
    response = session.get(f"{base_url}/instances")
    if response.status_code != 200:
        print("❌ 无法获取实例列表")
        return
    
    instances = response.json()
    print(f"\n📊 当前实例总数: {len(instances)}")
    
    # 需要保留的 profile
    keep_profiles = ["douyin_uploader", "douyin_user", "default"]
    
    # 分类实例
    to_delete = []
    to_keep = []
    
    for inst in instances:
        profile_name = inst.get("profileName", "")
        status = inst.get("status", "")
        inst_id = inst.get("id", "")
        
        # 临时 profile（带时间戳）
        if "_" in profile_name and profile_name.split("_")[-1].isdigit():
            to_delete.append(inst)
        # 测试 profile
        elif "test" in profile_name.lower() or "run_" in profile_name or "net_" in profile_name:
            to_delete.append(inst)
        # 停止的实例
        elif status == "stopped":
            to_delete.append(inst)
        # 保留的 profile
        elif any(keep in profile_name for keep in keep_profiles):
            to_keep.append(inst)
        else:
            to_delete.append(inst)
    
    print(f"\n📌 保留实例: {len(to_keep)}")
    for inst in to_keep:
        print(f"   ✅ {inst['profileName']} ({inst['id']}) - {inst['status']}")
    
    print(f"\n🗑️  删除实例: {len(to_delete)}")
    for inst in to_delete:
        print(f"   ❌ {inst['profileName']} ({inst['id']}) - {inst['status']}")
    
    if not to_delete:
        print("\n✅ 没有需要清理的实例")
        return
    
    # 确认
    print(f"\n⚠️  将删除 {len(to_delete)} 个实例")
    confirm = input("确认删除？(y/N): ")
    
    if confirm.lower() != 'y':
        print("❌ 取消删除")
        return
    
    # 删除实例
    print("\n🔄 开始删除...")
    deleted = 0
    failed = 0
    
    for inst in to_delete:
        inst_id = inst['id']
        profile_name = inst['profileName']
        
        try:
            response = session.delete(f"{base_url}/instances/{inst_id}", timeout=10)
            if response.status_code in [200, 204]:
                print(f"   ✅ 已删除: {profile_name} ({inst_id})")
                deleted += 1
            else:
                print(f"   ❌ 删除失败: {profile_name} ({inst_id}) - HTTP {response.status_code}")
                failed += 1
        except Exception as e:
            print(f"   ❌ 删除异常: {profile_name} ({inst_id}) - {e}")
            failed += 1
        
        time.sleep(0.5)  # 避免请求过快
    
    print("\n" + "="*70)
    print(f"✅ 清理完成！")
    print(f"   删除成功: {deleted}")
    print(f"   删除失败: {failed}")
    print(f"   保留实例: {len(to_keep)}")
    print("="*70)


if __name__ == "__main__":
    cleanup_instances()
