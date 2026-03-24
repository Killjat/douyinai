#!/usr/bin/env python3
"""运行单个测试"""

import sys
import os
from dotenv import load_dotenv

load_dotenv(override=True)

# 检查命令行参数
if len(sys.argv) < 2:
    print("用法:")
    print("  python3 run_test.py following    # 测试获取关注列表")
    print("  python3 run_test.py followers    # 测试获取粉丝列表")
    print("  python3 run_test.py works       # 测试获取作品数据")
    sys.exit(1)

test_type = sys.argv[1]

# 导入服务
from src.services.account_service_v2 import AccountServiceV2

# 创建服务
service = AccountServiceV2()

# 连接
print("\n连接到浏览器...")
if not service.connect("cyberstroll跨境电商", headless=False):
    print("❌ 连接失败")
    sys.exit(1)

print("✅ 连接成功\n")

# 执行测试
if test_type == "following":
    print("开始测试：获取关注列表")
    result = service.get_following_list(max_count=10)
elif test_type == "followers":
    print("开始测试：获取粉丝列表")
    result = service.get_followers_list(max_count=10)
elif test_type == "works":
    print("开始测试：获取作品数据")
    result = service.get_works_analytics(max_count=5)
else:
    print(f"❌ 未知测试类型: {test_type}")
    sys.exit(1)

# 输出结果
if result.get("success"):
    print("\n✅ 测试成功！")
    sys.exit(0)
else:
    print(f"\n❌ 测试失败: {result.get('error')}")
    sys.exit(1)
