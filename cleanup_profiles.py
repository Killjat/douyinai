#!/usr/bin/env python3
"""
清理 profiles 和实例
"""
import requests
import json

PINCHTAB_URL = "http://localhost:9867"

def main():
    print("="*60)
    print("清理工具")
    print("="*60)
    
    session = requests.Session()
    
    # 1. 停止所有实例
    print("\n[1/2] 停止所有实例...")
    instances_response = session.get(f"{PINCHTAB_URL}/instances", timeout=10)
    if instances_response.status_code == 200:
        instances = instances_response.json()
        for inst in instances:
            if inst.get("status") == "running":
                inst_id = inst["id"]
                print(f"   停止实例: {inst_id}")
                session.post(f"{PINCHTAB_URL}/instances/{inst_id}/stop", timeout=10)
    
    # 2. 删除 profiles（除了 cyberstroll跨境电商）
    print("\n[2/2] 删除 profiles...")
    profiles_response = session.get(f"{PINCHTAB_URL}/profiles", timeout=10)
    if profiles_response.status_code == 200:
        profiles = profiles_response.json()
        for profile in profiles:
            if profile["name"] != "cyberstroll跨境电商":
                profile_id = profile["id"]
                print(f"   删除: {profile['name']} ({profile_id})")
                session.delete(f"{PINCHTAB_URL}/profiles/{profile_id}", timeout=10)
    
    # 3. 验证
    print("\n[3/3] 验证结果...")
    final_profiles = session.get(f"{PINCHTAB_URL}/profiles", timeout=10).json()
    print(f"\n剩余 profiles: {len(final_profiles)}")
    for p in final_profiles:
        print(f"  - {p['name']}")
    
    print("\n✅ 清理完成！")

if __name__ == "__main__":
    main()
