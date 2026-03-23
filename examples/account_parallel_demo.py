#!/usr/bin/env python3
"""
账号管理 - 多 Tab 并行示例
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
    
    # 定义并行任务
    tasks = [
        "查看我的主页信息",
        "查看我的关注列表",
        "查看我的粉丝数量"
    ]
    
    # 并行执行
    result = service.manage_account_parallel(tasks)
    
    # 打印结果
    print("\n" + "="*70)
    print("任务结果详情")
    print("="*70)
    
    for r in result["results"]:
        print(f"\n任务: {r['task']}")
        print(f"状态: {'✅ 成功' if r.get('success') else '❌ 失败'}")
        if r.get("data"):
            print(f"数据: {r['data']}")
        if r.get("error"):
            print(f"错误: {r['error']}")

if __name__ == "__main__":
    main()
