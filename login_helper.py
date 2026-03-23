#!/usr/bin/env python3
"""
登录助手 - 打开浏览器让用户手动登录
登录后 cookies 会自动保存到 profile
"""

import sys
import time
sys.path.insert(0, '.')

from src.core.pinchtab_client import PinchTabClient

def main():
    print("="*70)
    print("抖音登录助手")
    print("="*70)
    
    profile_name = "douyin_cyberstroll跨境电商"
    
    print(f"\n使用 Profile: {profile_name}")
    print("登录后 cookies 会自动保存到这个 profile")
    
    # 创建客户端
    client = PinchTabClient()
    
    # 连接（会创建新实例）
    print("\n创建浏览器实例...")
    success = client.connect(profile_name, headless=False)
    
    if not success:
        print("❌ 创建实例失败")
        return False
    
    print(f"✅ 实例已创建: {client.instance_id}")
    
    # 导航到登录页
    print("\n导航到抖音...")
    client.navigate("https://www.douyin.com/", wait_seconds=3)
    
    print("\n" + "="*70)
    print("请在浏览器中手动登录")
    print("="*70)
    print("\n步骤:")
    print("1. 点击页面上的'登录'按钮")
    print("2. 使用扫码或密码登录")
    print("3. 登录成功后，按 Enter 继续...")
    
    input("\n按 Enter 继续...")
    
    # 验证登录状态
    print("\n验证登录状态...")
    client.navigate("https://www.douyin.com/user/self", wait_seconds=3)
    
    page_text = client.get_page_text()
    text = page_text.get("text", "")
    
    if "登录" in text[:200]:
        print("⚠️  似乎还未登录，请重试")
        return False
    else:
        print("✅ 登录成功！")
        print(f"✅ Cookies 已自动保存到 profile: {profile_name}")
        print("\n现在可以关闭浏览器，下次使用这个 profile 会自动登录")
    
    # 不清理实例，让用户手动关闭
    print("\n浏览器将保持打开，你可以手动关闭")
    
    return True

if __name__ == "__main__":
    main()
