#!/usr/bin/env python3
"""
测试进入直播间 - 保持浏览器打开以便查看
"""

import time
from dotenv import load_dotenv
from src.services import LiveService


def main():
    load_dotenv(override=True)
    
    print("\n" + "="*70)
    print("测试进入直播间 - 浏览器可见模式")
    print("="*70)
    
    service = LiveService()
    
    # 连接（非 headless 模式，可以看到浏览器）
    print("\n🔗 连接到浏览器...")
    if not service.connect(profile_name="douyin_uploader", headless=False):
        print("❌ 连接失败")
        return
    
    print("✅ 连接成功")
    
    # 直接导航到直播间
    live_url = "https://live.douyin.com/521891337444"
    print(f"\n🌐 导航到直播间: {live_url}")
    service.pinchtab.navigate(live_url, wait_seconds=5)
    
    print("\n✅ 已进入直播间")
    print("\n" + "="*70)
    print("浏览器将保持打开状态")
    print("请检查：")
    print("  1. 是否已登录（右上角是否显示用户头像）")
    print("  2. 是否能看到聊天输入框")
    print("  3. 页面是否完全加载")
    print("\n按 Ctrl+C 退出...")
    print("="*70)
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 退出")
        # 不清理实例，保持浏览器打开


if __name__ == "__main__":
    main()
