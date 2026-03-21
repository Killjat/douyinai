#!/usr/bin/env python3
"""
停止所有 PinchTab 实例
"""

import requests
import time


def stop_all_instances():
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    print("\n" + "="*70)
    print("停止所有 PinchTab 实例")
    print("="*70)
    
    # 获取所有实例
    response = session.get(f"{base_url}/instances")
    if response.status_code != 200:
        print("❌ 无法获取实例列表")
        return
    
    instances = response.json()
    running = [i for i in instances if i.get("status") == "running"]
    
    print(f"\n📊 运行中的实例: {len(running)}")
    
    if not running:
        print("✅ 没有运行中的实例")
        return
    
    # 停止所有运行中的实例
    print("\n🔄 开始停止...")
    stopped = 0
    failed = 0
    
    for inst in running:
        inst_id = inst['id']
        profile_name = inst['profileName']
        
        try:
            response = session.post(f"{base_url}/instances/{inst_id}/stop", timeout=10)
            if response.status_code == 200:
                print(f"   ✅ 已停止: {profile_name} ({inst_id})")
                stopped += 1
            else:
                print(f"   ❌ 停止失败: {profile_name} ({inst_id}) - HTTP {response.status_code}")
                failed += 1
        except Exception as e:
            print(f"   ❌ 停止异常: {profile_name} ({inst_id}) - {e}")
            failed += 1
        
        time.sleep(0.3)
    
    print("\n" + "="*70)
    print(f"✅ 停止完成！")
    print(f"   停止成功: {stopped}")
    print(f"   停止失败: {failed}")
    print("\n💡 建议：重启 PinchTab 服务以完全清理实例")
    print("="*70)


if __name__ == "__main__":
    stop_all_instances()
