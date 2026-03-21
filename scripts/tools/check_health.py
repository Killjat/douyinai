#!/usr/bin/env python3
"""
检查 PinchTab 系统健康状态
监控实例和 profile 数量，避免僵尸实例累积
"""

import requests
import sys


def check_health():
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    print("\n" + "="*70)
    print("PinchTab 系统健康检查")
    print("="*70)
    
    health_ok = True
    num_running = 0
    num_total_instances = 0
    num_total_profiles = 0
    
    # 1. 检查实例
    print("\n📊 实例状态:")
    try:
        response = session.get(f"{base_url}/instances", timeout=5)
        if response.status_code != 200:
            print(f"   ❌ 无法获取实例列表: HTTP {response.status_code}")
            return False
        
        instances = response.json()
        running = [i for i in instances if i.get("status") == "running"]
        stopped = [i for i in instances if i.get("status") == "stopped"]
        error = [i for i in instances if i.get("status") == "error"]
        
        num_running = len(running)
        num_total_instances = len(instances)
        
        print(f"   总数: {num_total_instances}")
        print(f"   运行中: {num_running}")
        print(f"   已停止: {len(stopped)}")
        print(f"   错误: {len(error)}")
        
        # 健康检查
        if num_running > 5:
            print(f"   ⚠️  警告：运行中的实例过多（{num_running} 个）")
            print(f"      建议运行: python3 stop_all_instances.py")
            health_ok = False
        elif num_running > 0:
            print(f"   ℹ️  有 {num_running} 个实例正在运行")
        else:
            print(f"   ✅ 没有运行中的实例")
        
        if num_total_instances > 10:
            print(f"   ⚠️  警告：实例总数过多（{num_total_instances} 个）")
            print(f"      建议重启 PinchTab 服务以清理")
            health_ok = False
        
        # 显示运行中的实例详情
        if running:
            print(f"\n   运行中的实例:")
            for inst in running:
                profile = inst.get("profileName", "N/A")
                inst_id = inst.get("id", "N/A")
                port = inst.get("port", "N/A")
                print(f"      - {profile:30s} ({inst_id}) port:{port}")
    
    except Exception as e:
        print(f"   ❌ 检查失败: {e}")
        return False
    
    # 2. 检查 Profiles
    print("\n📁 Profile 状态:")
    try:
        response = session.get(f"{base_url}/profiles", timeout=5)
        if response.status_code != 200:
            print(f"   ❌ 无法获取 profile 列表: HTTP {response.status_code}")
            return False
        
        profiles = response.json()
        num_total_profiles = len(profiles)
        total_size = sum(p.get("sizeMB", 0) for p in profiles)
        
        print(f"   总数: {num_total_profiles}")
        print(f"   总大小: {total_size:.1f} MB")
        
        # 健康检查
        if num_total_profiles > 5:
            print(f"   ⚠️  警告：Profile 数量过多（{num_total_profiles} 个）")
            print(f"      建议运行: python3 cleanup_profiles.py")
            health_ok = False
        else:
            print(f"   ✅ Profile 数量正常")
        
        # 显示 profile 列表
        print(f"\n   Profiles:")
        for prof in sorted(profiles, key=lambda x: x.get("name", "")):
            name = prof.get("name", "N/A")
            size = prof.get("sizeMB", 0)
            prof_running = prof.get("running", False)
            status = "🟢 运行中" if prof_running else "⚪ 空闲"
            print(f"      {status} {name:35s} {size:8.1f} MB")
    
    except Exception as e:
        print(f"   ❌ 检查失败: {e}")
        return False
    
    # 3. 总结
    print("\n" + "="*70)
    if health_ok:
        print("✅ 系统健康状态良好")
    else:
        print("⚠️  系统需要清理")
        print("\n建议操作:")
        if num_running > 5:
            print("  1. 停止多余的实例: python3 stop_all_instances.py")
        if num_total_profiles > 5:
            print("  2. 清理多余的 profiles: python3 cleanup_profiles.py")
        if num_total_instances > 10:
            print("  3. 重启 PinchTab 服务")
    print("="*70)
    
    return health_ok


def main():
    healthy = check_health()
    sys.exit(0 if healthy else 1)


if __name__ == "__main__":
    main()
