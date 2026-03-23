#!/usr/bin/env python3
"""
Profile 注册示例
演示如何注册和管理新的抖音 Profile

推荐使用 CLI 命令：
  python cli.py register
  python cli.py profiles
  python cli.py delete-profile <名称>
"""

import sys
sys.path.insert(0, '.')

from src.services.profile_service import ProfileService


def main():
    """注册抖音 Profile 示例"""

    print("\n" + "="*60)
    print("Profile 注册示例")
    print("="*60)
    print("\n💡 推荐使用 CLI 命令：")
    print("   python cli.py register    # 注册新账号")
    print("   python cli.py profiles     # 查看所有账号")
    print("   python cli.py delete-profile <名称>  # 删除账号")
    print("")

    # 创建服务
    service = ProfileService()

    # 列出现有 profiles
    print("\n[1] 列出现有 Profiles...")
    profiles_result = service.list_profiles()

    if profiles_result["success"]:
        print(f"\n共有 {profiles_result['count']} 个 Profile:")
        for i, profile in enumerate(profiles_result["profiles"], 1):
            print(f"  {i}. {profile['name']} ({profile.get('sizeMB', 0):.1f} MB)")

    # 注册新的抖音 Profile
    print("\n[2] 注册新 Profile...")
    print("（如需注册，请运行: python cli.py register）")

    # 询问是否继续
    choice = input("\n是否继续注册新 Profile? (y/n): ").lower()
    if choice != 'y':
        print("已取消")
        return

    result = service.register_douyin_profile()

    print("\n" + "="*60)
    if result["success"]:
        print(f"\n✅ 注册成功！")
        print(f"Profile 名称: {result['profile_name']}")
        print(f"抖音昵称: {result['nickname']}")
        print(f"\n后续使用示例:")
        print(f"  python cli.py chat 喜宝 --account {result['profile_name']}")
        print(f"  python cli.py upload video.mp4 --account {result['profile_name']}")

        # 再次列出所有 profiles
        print("\n[3] 更新后的 Profile 列表...")
        profiles_result = service.list_profiles()

        if profiles_result["success"]:
            print(f"\n共有 {profiles_result['count']} 个 Profile:")
            for i, profile in enumerate(profiles_result["profiles"], 1):
                print(f"  {i}. {profile['name']} ({profile.get('sizeMB', 0):.1f} MB)")
    else:
        print(f"\n❌ 注册失败: {result['message']}")

    print("\n" + "="*60)


if __name__ == "__main__":
    main()
