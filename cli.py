#!/usr/bin/env python3
"""
抖音自动化平台 - 命令行工具
"""

import sys
from pathlib import Path
from dotenv import load_dotenv

from src.services import LiveService, UploadService


def main():
    """主函数"""
    load_dotenv(override=True)
    
    # 解析命令行参数
    if len(sys.argv) < 2:
        print("用法:")
        print("  python cli.py chat <主播名字> [消息] [--account 账号名]")
        print("  python cli.py upload <视频路径> [标题] [--account 账号名]")
        print("  python cli.py batch-upload <视频目录> [标题前缀] [--account 账号名]")
        print("")
        print("示例:")
        print("  python cli.py chat 喜宝")
        print("  python cli.py chat 喜宝 '你好主播' --account 张三")
        print("  python cli.py upload videos/test.mp4")
        print("  python cli.py upload videos/test.mp4 '我的视频标题' --account 李四")
        print("  python cli.py batch-upload videos/ '每日分享-'")
        print("")
        print("说明:")
        print("  --account: 指定抖音账号名称（默认: cyberstroll跨境电商）")
        return
    
    command = sys.argv[1]
    
    # 解析 --account 参数
    account_name = "douyin_cyberstroll跨境电商"  # 默认账号
    if "--account" in sys.argv:
        account_index = sys.argv.index("--account")
        if account_index + 1 < len(sys.argv):
            account_name = f"douyin_{sys.argv[account_index + 1]}"
            # 移除 --account 参数
            sys.argv.pop(account_index + 1)
            sys.argv.pop(account_index)
    
    if command == "chat":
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
    
    else:
        print(f"❌ 未知命令: {command}")
        print("支持的命令: chat, upload, batch-upload")


if __name__ == "__main__":
    main()
