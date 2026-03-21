#!/usr/bin/env python3
"""
测试实例自动清理功能
"""

import requests
from src.core import PinchTabClient


def get_instance_count():
    """获取当前实例数量"""
    response = requests.get("http://localhost:9867/instances")
    instances = response.json()
    running = [i for i in instances if i['status'] == 'running']
    return len(running), len(instances)


def main():
    print("\n" + "="*70)
    print("测试实例自动清理功能")
    print("="*70)
    
    # 检查初始状态
    running_before, total_before = get_instance_count()
    print(f"\n📊 初始状态: 运行中 {running_before}, 总数 {total_before}")
    
    # 测试 1: 创建实例并自动清理
    print(f"\n{'='*70}")
    print("测试 1: 创建实例并自动清理")
    print(f"{'='*70}")
    
    client = PinchTabClient()
    if client.connect("douyin_uploader", headless=True):
        print(f"✅ 连接成功")
        
        running_during, total_during = get_instance_count()
        print(f"📊 连接后: 运行中 {running_during}, 总数 {total_during}")
        
        # 手动清理
        client.cleanup()
        
        import time
        time.sleep(2)
        
        running_after, total_after = get_instance_count()
        print(f"📊 清理后: 运行中 {running_after}, 总数 {total_after}")
        
        if running_after < running_during:
            print(f"✅ 清理成功！运行中实例减少了 {running_during - running_after} 个")
        else:
            print(f"⚠️  清理可能失败，运行中实例数量未减少")
    else:
        print(f"❌ 连接失败")
    
    # 测试 2: 使用 with 语句自动清理
    print(f"\n{'='*70}")
    print("测试 2: 使用 with 语句自动清理")
    print(f"{'='*70}")
    
    running_before2, _ = get_instance_count()
    print(f"📊 测试前: 运行中 {running_before2}")
    
    with PinchTabClient() as client:
        if client.connect("douyin_uploader", headless=True):
            print(f"✅ 连接成功")
            running_during2, _ = get_instance_count()
            print(f"📊 连接后: 运行中 {running_during2}")
    
    import time
    time.sleep(2)
    
    running_after2, _ = get_instance_count()
    print(f"📊 退出 with 后: 运行中 {running_after2}")
    
    if running_after2 < running_during2:
        print(f"✅ with 语句自动清理成功！")
    else:
        print(f"⚠️  with 语句清理可能失败")
    
    print("\n" + "="*70)
    print("测试完成")
    print("="*70)


if __name__ == "__main__":
    main()
