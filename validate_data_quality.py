#!/usr/bin/env python3
"""
验证三个 CLI 功能的数据质量
"""

import json
from src.services.account_service import AccountService


def validate_user_list(data: dict, list_type: str):
    """验证用户列表数据质量"""
    print(f"\n{'='*70}")
    print(f"验证 {list_type} 列表数据质量")
    print(f"{'='*70}")

    issues = []

    # 1. 检查 success 字段
    if not data.get("success"):
        issues.append("❌ success 字段为 False")
        error = data.get("error", "未知错误")
        issues.append(f"   错误信息: {error}")
        return issues

    # 2. 检查用户数量
    users = data.get("users", [])
    count = data.get("count", 0)

    if len(users) == 0:
        issues.append("⚠️  用户列表为空")
        return issues

    if count != len(users):
        issues.append(f"❌ count ({count}) 与实际用户数 ({len(users)}) 不一致")

    print(f"✅ 成功字段: True")
    print(f"✅ 用户数量: {len(users)}")

    # 3. 检查每个用户的数据完整性
    required_fields = ["nickname"]
    optional_fields = ["douyin_id", "location", "description", "is_live"]

    valid_users = 0
    for i, user in enumerate(users, 1):
        print(f"\n用户 {i}:")
        # 必需字段
        for field in required_fields:
            value = user.get(field)
            if value is None or value == "":
                issues.append(f"   ❌ 缺少必需字段 {field}")
            elif isinstance(value, str) and len(value) < 2:
                issues.append(f"   ⚠️  {field} 值过短: '{value}'")
            else:
                print(f"   ✅ {field}: {value}")

        # 可选字段
        for field in optional_fields:
            value = user.get(field)
            if value:
                if field == "is_live" and not isinstance(value, bool):
                    issues.append(f"   ❌ {field} 应为布尔值，实际: {type(value)}")
                else:
                    print(f"   ✅ {field}: {value}")
            else:
                print(f"   ⬜ {field}: None")

        valid_users += 1

    # 4. 数据质量评分
    if len(issues) == 0:
        print(f"\n{'='*70}")
        print(f"✅ {list_type} 列表数据质量: 优秀")
        print(f"{'='*70}")
    else:
        print(f"\n{'='*70}")
        print(f"⚠️  {list_type} 列表数据质量问题: {len(issues)} 个")
        for issue in issues:
            print(issue)
        print(f"{'='*70}")

    return issues


def validate_works_analytics(data: dict):
    """验证作品分析数据质量"""
    print(f"\n{'='*70}")
    print(f"验证作品分析数据质量")
    print(f"{'='*70}")

    issues = []

    # 1. 检查 success 字段
    if not data.get("success"):
        issues.append("❌ success 字段为 False")
        error = data.get("error", "未知错误")
        issues.append(f"   错误信息: {error}")
        return issues

    # 2. 检查作品数量
    works = data.get("works", [])
    total_count = data.get("total_count", 0)
    count = data.get("count", 0)

    if len(works) == 0:
        issues.append("⚠️  作品列表为空")
        return issues

    if count != len(works):
        issues.append(f"❌ count ({count}) 与实际作品数 ({len(works)}) 不一致")

    if total_count < len(works):
        issues.append(f"❌ total_count ({total_count}) 小于实际作品数 ({len(works)})")

    print(f"✅ 成功字段: True")
    print(f"✅ 总作品数: {total_count}")
    print(f"✅ 分析作品数: {len(works)}")

    # 3. 检查每个作品的数据完整性
    required_fields = ["title", "likes", "comments", "shares", "publish_time"]

    valid_works = 0
    for i, work in enumerate(works, 1):
        print(f"\n作品 {i}:")

        for field in required_fields:
            value = work.get(field)

            if value is None:
                issues.append(f"   ❌ 缺少字段 {field}")
            elif field in ["likes", "comments", "shares"]:
                # 数字类型检查
                if not isinstance(value, int) or value < 0:
                    issues.append(f"   ❌ {field} 应为非负整数，实际: {value} (类型: {type(value)})")
                else:
                    print(f"   ✅ {field}: {value}")
            elif field == "title":
                if not isinstance(value, str) or len(value) == 0:
                    issues.append(f"   ❌ title 应为非空字符串，实际: {value}")
                else:
                    print(f"   ✅ {field}: {value}")
            elif field == "publish_time":
                if not isinstance(value, str) or len(value) == 0:
                    issues.append(f"   ❌ publish_time 应为非空字符串，实际: {value}")
                else:
                    print(f"   ✅ {field}: {value}")

        valid_works += 1

    # 4. 数据质量评分
    if len(issues) == 0:
        print(f"\n{'='*70}")
        print(f"✅ 作品分析数据质量: 优秀")
        print(f"{'='*70}")
    else:
        print(f"\n{'='*70}")
        print(f"⚠️  作品分析数据质量问题: {len(issues)} 个")
        for issue in issues:
            print(issue)
        print(f"{'='*70}")

    return issues


def validate_all_functions():
    """验证所有三个功能"""
    service = AccountService()
    profile_name = "cyberstroll跨境电商"

    print(f"\n{'#'*70}")
    print(f"# 验证 CLI 三个功能的数据质量")
    print(f"{'#'*70}")
    print(f"使用的 Profile: {profile_name}")
    print(f"{'#'*70}")

    # 连接
    print(f"\n正在连接到 Profile...")
    if not service.connect(profile_name=profile_name, headless=False):
        print("❌ 连接失败，无法继续测试")
        return

    print("✅ 连接成功\n")

    # 1. 测试关注列表
    print(f"\n{'#'*70}")
    print(f"# 测试 1: 关注列表")
    print(f"{'#'*70}")
    following_data = service.get_following_with_live_status(max_count=10)
    following_issues = validate_user_list(following_data, "关注")

    # 保存结果
    with open("test_result_following.json", "w", encoding="utf-8") as f:
        json.dump(following_data, f, ensure_ascii=False, indent=2)
    print(f"\n💾 结果已保存到: test_result_following.json")

    # 2. 测试粉丝列表
    print(f"\n{'#'*70}")
    print(f"# 测试 2: 粉丝列表")
    print(f"{'#'*70}")
    followers_data = service.get_followers_detailed(max_count=10)
    followers_issues = validate_user_list(followers_data, "粉丝")

    # 保存结果
    with open("test_result_followers.json", "w", encoding="utf-8") as f:
        json.dump(followers_data, f, ensure_ascii=False, indent=2)
    print(f"\n💾 结果已保存到: test_result_followers.json")

    # 3. 测试作品分析
    print(f"\n{'#'*70}")
    print(f"# 测试 3: 作品分析")
    print(f"{'#'*70}")
    works_data = service.get_works_analytics(max_count=10)
    works_issues = validate_works_analytics(works_data)

    # 保存结果
    with open("test_result_works.json", "w", encoding="utf-8") as f:
        json.dump(works_data, f, ensure_ascii=False, indent=2)
    print(f"\n💾 结果已保存到: test_result_works.json")

    # 总结
    print(f"\n{'#'*70}")
    print(f"# 数据质量验证总结")
    print(f"{'#'*70}")

    total_issues = len(following_issues) + len(followers_issues) + len(works_issues)

    print(f"\n关注列表问题: {len(following_issues)} 个")
    print(f"粉丝列表问题: {len(followers_issues)} 个")
    print(f"作品分析问题: {len(works_issues)} 个")
    print(f"\n总计问题: {total_issues} 个")

    if total_issues == 0:
        print(f"\n✅ 所有功能数据质量验证通过！")
    else:
        print(f"\n⚠️  发现 {total_issues} 个数据质量问题")
        print(f"\n建议:")
        print(f"1. 查看保存的 JSON 文件了解详细数据")
        print(f"2. 检查页面结构是否发生变化")
        print(f"3. 调整 AI 提取 prompt 或降级方案")

    print(f"{'#'*70}\n")

    # 清理
    service.pinchtab.cleanup()


if __name__ == "__main__":
    validate_all_functions()
