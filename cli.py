#!/usr/bin/env python3
"""
抖音自动化平台 - 命令行工具
"""

import sys
from pathlib import Path
from dotenv import load_dotenv

from src.services import LiveService, UploadService, AccountService, ProfileService


def main():
    """主函数"""
    load_dotenv(override=True)

    # 解析命令行参数
    if len(sys.argv) < 2:
        print("用法:")
        print("  python cli.py register                    # 注册新账号 Profile")
        print("  python cli.py profiles                     # 列出所有 Profile")
        print("  python cli.py delete-profile <名称>         # 删除指定 Profile")
        print("  python cli.py chat <主播名字> [消息] [--account 账号名]")
        print("  python cli.py upload <视频路径> [标题] [--account 账号名]")
        print("  python cli.py batch-upload <视频目录> [标题前缀] [--account 账号名]")
        print("  python cli.py account <任务描述> [--account 账号名]")
        print("  python cli.py account following [--account 账号名]      # 获取关注列表及直播状态")
        print("  python cli.py account followers [--account 账号名]      # 获取粉丝详细信息")
        print("  python cli.py account works [--account 账号名]          # 获取作品数据分析")
        print("")
        print("示例:")
        print("  python cli.py register                    # 扫码注册新账号")
        print("  python cli.py profiles                     # 查看所有已注册账号")
        print("  python cli.py delete-profile 张三           # 删除张三的 Profile")
        print("  python cli.py chat 喜宝")
        print("  python cli.py chat 喜宝 '你好主播' --account 张三")
        print("  python cli.py upload videos/test.mp4")
        print("  python cli.py upload videos/test.mp4 '我的视频标题' --account 李四")
        print("  python cli.py batch-upload videos/ '每日分享-'")
        print("  python cli.py account '查看我的主页信息'")
        print("  python cli.py account '编辑个人简介为：AI自动化专家' --account 张三")
        print("  python cli.py account '查看我的关注列表'")
        print("  python cli.py account following             # 查看关注列表及谁在直播")
        print("  python cli.py account followers             # 查看粉丝详细信息")
        print("  python cli.py account works                 # 查看作品数据分析")
        print("")
        print("说明:")
        print("  --account: 指定抖音账号名称（默认: cyberstroll跨境电商）")
        return
    
    command = sys.argv[1]

    # 解析 --account 参数（必须指定）
    if "--account" not in sys.argv:
        print("❌ 请用 --account 指定 profile 名称")
        print("示例: python cli.py account info --account cyberstroll跨境电商")
        print("\n可用 profiles:")
        try:
            import requests
            profiles = requests.get("http://localhost:9867/profiles", timeout=5).json()
            for p in profiles:
                print(f"  {p['name']}")
        except:
            print("  (无法获取，请确认 PinchTab 已启动)")
        return

    account_index = sys.argv.index("--account")
    if account_index + 1 >= len(sys.argv):
        print("❌ --account 参数需要指定 profile 名称")
        return
    account_name = sys.argv[account_index + 1]
    sys.argv.pop(account_index + 1)
    sys.argv.pop(account_index)
    
    if command == "register":
        print("\n" + "="*60)
        print("注册新的抖音 Profile")
        print("="*60)

        service = ProfileService()
        result = service.register_douyin_profile()

        print("\n" + "="*60)
        if result["success"]:
            print("✅ 注册成功")
            print(f"Profile 名称: {result['profile_name']}")
            print(f"抖音昵称: {result['nickname']}")
            print(f"\n使用方式:")
            print(f"  python cli.py chat 喜宝 --account {result['profile_name']}")
        else:
            print("❌ 注册失败")
            print(f"原因: {result['message']}")
        print("="*60)

        sys.exit(0 if result["success"] else 1)

    elif command == "profiles":
        print("\n" + "="*60)
        print("所有 Profile 列表")
        print("="*60)

        service = ProfileService()
        result = service.list_profiles()

        if result["success"]:
            print(f"\n共有 {result['count']} 个 Profile:\n")
            for i, profile in enumerate(result["profiles"], 1):
                print(f"{i}. {profile['name']}")
                print(f"   ID: {profile['id']}")
                print(f"   大小: {profile.get('sizeMB', 0):.1f} MB")
                if profile.get("createdAt"):
                    from datetime import datetime
                    created = datetime.fromisoformat(profile["createdAt"].replace('Z', '+00:00'))
                    print(f"   创建时间: {created.strftime('%Y-%m-%d %H:%M:%S')}")
                print()
        else:
            print(f"❌ 获取失败: {result['message']}")

        print("="*60)
        sys.exit(0 if result["success"] else 1)

    elif command == "delete-profile":
        if len(sys.argv) < 3:
            print("❌ 请指定要删除的 Profile 名称")
            print("示例: python cli.py delete-profile 张三")
            return

        profile_name = sys.argv[2]

        print(f"\n⚠️  确认要删除 Profile '{profile_name}' 吗？")
        confirm = input("请输入 'yes' 确认删除: ")

        if confirm.lower() != "yes":
            print("已取消删除")
            return

        service = ProfileService()
        result = service.delete_profile(profile_name)

        print("\n" + "="*60)
        if result["success"]:
            print(f"✅ {result['message']}")
        else:
            print(f"❌ {result['message']}")
        print("="*60)

        sys.exit(0 if result["success"] else 1)

    elif command == "chat":
        if len(sys.argv) < 3:
            print("❌ 请指定主播名字")
            print("示例: python cli.py chat 喜宝")
            return
        
        keyword = sys.argv[2]
        message = sys.argv[3] if len(sys.argv) > 3 else "hello 我是ai"
        
        # 创建服务
        service = LiveService()
        
        # 连接
        if not service.connect(profile_name=account_name, headless=False):
            print("❌ 连接失败")
            return
        
        # 进入直播间并发送消息
        success = service.enter_and_chat(keyword, message)
        
        sys.exit(0 if success else 1)
    
    elif command == "upload":
        if len(sys.argv) < 3:
            print("❌ 请指定视频文件路径")
            print("示例: python cli.py upload videos/test.mp4")
            return
        
        video_path = Path(sys.argv[2])
        title = sys.argv[3] if len(sys.argv) > 3 else None
        
        if not video_path.exists():
            print(f"❌ 视频文件不存在: {video_path}")
            return
        
        # 创建服务
        service = UploadService()
        
        # 连接
        if not service.connect(profile_name=account_name, headless=False):
            print("❌ 连接失败")
            return
        
        # 上传视频
        success = service.upload_video(video_path, title=title)
        
        sys.exit(0 if success else 1)
    
    elif command == "batch-upload":
        if len(sys.argv) < 3:
            print("❌ 请指定视频目录")
            print("示例: python cli.py batch-upload videos/")
            return
        
        video_dir = Path(sys.argv[2])
        title_prefix = sys.argv[3] if len(sys.argv) > 3 else ""
        
        if not video_dir.exists() or not video_dir.is_dir():
            print(f"❌ 目录不存在: {video_dir}")
            return
        
        # 创建服务
        service = UploadService()
        
        # 连接
        if not service.connect(profile_name=account_name, headless=False):
            print("❌ 连接失败")
            return
        
        # 批量上传
        stats = service.batch_upload(video_dir, title_prefix=title_prefix)
        
        sys.exit(0 if stats["failed"] == 0 else 1)
    
    elif command == "account":
        # 检查是否指定了具体功能
        if len(sys.argv) < 3:
            print("❌ 请指定子命令")
            print("示例:")
            print("  python cli.py account info              # 昵称、简介、抖音号")
            print("  python cli.py account followers [N]     # 粉丝列表")
            print("  python cli.py account following [N]     # 关注列表")
            print("  python cli.py account works [N]         # 作品数据")
            print("  python cli.py account '任意任务描述'     # AI 驱动")
            return

        subcommand = sys.argv[2]

        service = AccountService()

        if not service.connect(profile_name=account_name, headless=False):
            print("❌ 连接失败")
            return

        if subcommand == "info":
            service.get_profile_info()
        elif subcommand == "followers":
            n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
            service.get_followers(max_count=n)
        elif subcommand == "following":
            n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
            service.get_following(max_count=n)
        elif subcommand == "following-detail":
            n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
            service.get_following_with_detail(max_count=n)
        elif subcommand == "following-comments":
            n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
            service.get_following_with_detail(max_count=n, with_comments=True)
        elif subcommand == "followers-detail":
            n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
            service.get_followers_with_detail(max_count=n)
        elif subcommand == "followers-comments":
            n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
            service.get_followers_with_detail(max_count=n, with_comments=True)
        elif subcommand == "works":
            n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
            service.get_works(max_count=n)
        elif subcommand == "works-comments":
            n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
            service.get_works_with_comments(max_works=n)
        else:
            success = service.manage_account(subcommand)
            sys.exit(0 if success else 1)
    
    else:
        print(f"❌ 未知命令: {command}")
        print("支持的命令: register, profiles, delete-profile, chat, upload, batch-upload, account")


if __name__ == "__main__":
    main()
