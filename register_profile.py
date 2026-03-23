#!/usr/bin/env python3
"""
抖音 Profile 注册工具（已集成到 cli.py）

推荐使用方式：
  python cli.py register

旧方式（仍然支持）：
  python register_profile.py
"""

import sys
sys.path.insert(0, '.')

from src.services.profile_service import ProfileService


def main():
    print("\n" + "="*60)
    print("抖音 Profile 注册工具")
    print("="*60)
    print("\n💡 提示：推荐使用 cli.py 命令")
    print("   python cli.py register")
    print("")

    service = ProfileService()
    result = service.register_douyin_profile()

    print("\n" + "="*60)
    if result["success"]:
        print("✅ 注册成功")
        print(f"Profile 名称: {result['profile_name']}")
        print(f"抖音昵称: {result['nickname']}")
        print(f"\n使用方式:")
        print(f"  python cli.py chat 喜宝 --account {result['profile_name']}")
        print(f"  python cli.py upload video.mp4 --account {result['profile_name']}")
    else:
        print("❌ 注册失败")
        print(f"原因: {result['message']}")
    print("="*60)


if __name__ == "__main__":
    main()
