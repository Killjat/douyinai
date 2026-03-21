#!/usr/bin/env python3
"""
登录抖音用户账号
用于直播间互动
"""

import time
import requests
from pathlib import Path


def main():
    print("\n" + "="*70)
    print("登录抖音用户账号")
    print("="*70)
    
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    # 步骤 1: 创建或使用已有实例
    print("\n📍 步骤 1: 创建浏览器实例...")
    
    response = session.get(f"{base_url}/instances")
    instances = response.json()
    
    instance_id = None
    profile_name = "douyin_uploader"  # 使用已有的实例
    
    # 查找是否已存在
    for inst in instances:
        if inst.get("profileName") == profile_name:
            instance_id = inst["id"]
            status = inst.get("status", "unknown")
            print(f"   ✅ 找到已存在实例: {instance_id} (状态: {status})")
            
            # 如果实例状态不是 running，删除它并重新创建
            if status != "running":
                print(f"   ⚠️  实例状态异常，删除并重新创建...")
                try:
                    session.delete(f"{base_url}/instances/{instance_id}")
                    time.sleep(2)
                except Exception:
                    pass
                instance_id = None
            break
    
    # 如果不存在，创建新实例
    if not instance_id:
        print(f"   🆕 创建新实例: {profile_name}")
        response = session.post(
            f"{base_url}/instances/launch",
            json={
                "name": profile_name,
                "headless": False
            }
        )
        
        if response.status_code in [200, 201]:
            instance_id = response.json()["id"]
            print(f"   ✅ 实例创建成功: {instance_id}")
            
            # 等待实例启动
            print(f"   ⏳ 等待实例启动...")
            for i in range(10):
                time.sleep(2)
                status_response = session.get(f"{base_url}/instances")
                if status_response.status_code == 200:
                    for inst in status_response.json():
                        if inst["id"] == instance_id and inst["status"] == "running":
                            print(f"   ✅ 实例已启动")
                            break
                    else:
                        continue
                    break
            else:
                print(f"   ⚠️  实例启动超时")
        else:
            print(f"   ❌ 创建失败: {response.status_code}")
            return False
    
    # 获取标签页
    response = session.get(f"{base_url}/instances/{instance_id}/tabs")
    tabs = response.json()
    
    if isinstance(tabs, list) and len(tabs) > 0:
        tab_id = tabs[0]["id"]
        print(f"   ✅ 使用已有标签页: {tab_id}")
    else:
        print(f"   🆕 创建新标签页...")
        response = session.post(
            f"{base_url}/instances/{instance_id}/tabs/open",
            json={"url": "about:blank"}
        )
        result = response.json()
        if "id" in result:
            tab_id = result["id"]
        elif isinstance(result, list) and len(result) > 0:
            tab_id = result[0]["id"]
        else:
            print(f"   ❌ 无法创建标签页: {result}")
            return False
        print(f"   ✅ 标签页: {tab_id}")
    
    # 步骤 2: 导航到抖音首页
    print("\n📍 步骤 2: 打开抖音首页...")
    
    session.post(
        f"{base_url}/tabs/{tab_id}/navigate",
        json={"url": "https://www.douyin.com/"}
    )
    
    time.sleep(3)
    
    # 步骤 3: 检查登录状态
    print("\n📍 步骤 3: 检查登录状态...")
    
    response = session.get(f"{base_url}/tabs/{tab_id}/text")
    page_text = response.json().get("text", "")
    
    if "登录" in page_text or "扫码" in page_text:
        print("\n   ⚠️  未登录，需要手动登录")
        print("\n" + "="*70)
        print("请在浏览器中完成登录：")
        print("="*70)
        print("\n方式 1：扫码登录")
        print("   1. 打开抖音 APP")
        print("   2. 扫描浏览器中的二维码")
        print("   3. 确认登录")
        print("\n方式 2：账号密码登录")
        print("   1. 点击'密码登录'")
        print("   2. 输入手机号和密码")
        print("   3. 完成验证")
        print("\n" + "="*70)
        print("登录完成后，按 Enter 继续...")
        print("="*70)
        
        input()
        
        # 再次检查
        print("\n📍 验证登录状态...")
        response = session.get(f"{base_url}/tabs/{tab_id}/text")
        page_text = response.json().get("text", "")
        
        if "登录" in page_text or "扫码" in page_text:
            print("   ❌ 仍未登录")
            return False
        else:
            print("   ✅ 登录成功！")
    else:
        print("   ✅ 已登录")
    
    # 步骤 4: 保存登录状态
    print("\n📍 步骤 4: 保存登录状态...")
    
    # 获取 cookies
    response = session.get(f"{base_url}/tabs/{tab_id}/cookies")
    if response.status_code == 200:
        cookies = response.json()
        
        # 保存到文件
        import json
        cookies_file = Path("data/sessions/douyin_cookies.json")
        cookies_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(cookies_file, 'w', encoding='utf-8') as f:
            json.dump(cookies, f, indent=2, ensure_ascii=False)
        
        print(f"   ✅ Cookies 已保存: {cookies_file}")
        print(f"   ✅ 共 {len(cookies)} 个 cookies")
    
    # 截图
    print("\n📸 截图保存...")
    response = session.get(
        f"{base_url}/tabs/{tab_id}/screenshot",
        params={"quality": 80}
    )
    
    if response.status_code == 200:
        import base64
        from datetime import datetime
        
        screenshot_data = response.json()
        if "base64" in screenshot_data:
            image_data = base64.b64decode(screenshot_data["base64"])
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_file = Path(f"data/screenshots/login_{timestamp}.png")
            screenshot_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(screenshot_file, 'wb') as f:
                f.write(image_data)
            print(f"   ✅ 截图: {screenshot_file}")
    
    print("\n" + "="*70)
    print("✅ 登录完成！")
    print("="*70)
    print(f"\n实例信息：")
    print(f"   Profile: {profile_name}")
    print(f"   Instance ID: {instance_id}")
    print(f"   Tab ID: {tab_id}")
    print(f"\n现在可以运行互动脚本了：")
    print(f"   python3 complete_live_chat.py 柳思思")
    
    return True


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
