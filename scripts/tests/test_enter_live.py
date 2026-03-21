#!/usr/bin/env python3
"""
测试进入直播间功能
验证能否成功从搜索页面进入直播间
"""

import time
import requests
from pathlib import Path
import base64
from datetime import datetime


def test_enter_live_room(keyword: str = "三两三居酒屋"):
    """测试进入直播间"""
    print("\n" + "="*70)
    print(f"测试进入直播间：{keyword}")
    print("="*70)
    
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    # 步骤 1: 连接到已有实例
    print("\n📍 步骤 1: 连接到浏览器实例...")
    response = session.get(f"{base_url}/instances")
    instances = response.json()
    
    instance_id = None
    for inst in instances:
        if inst.get("status") == "running":
            instance_id = inst["id"]
            print(f"   ✅ 找到运行中的实例: {instance_id}")
            break
    
    if not instance_id:
        print("   ❌ 没有运行中的实例")
        return False
    
    # 获取标签页
    response = session.get(f"{base_url}/instances/{instance_id}/tabs")
    tabs = response.json()
    
    if not tabs or len(tabs) == 0:
        print("   ❌ 没有标签页")
        return False
    
    tab_id = tabs[0]["id"]
    print(f"   ✅ 标签页: {tab_id}")
    
    # 步骤 2: 导航到搜索页面
    print(f"\n📍 步骤 2: 导航到搜索页面...")
    search_url = f"https://www.douyin.com/search/{keyword}?type=live"
    response = session.post(
        f"{base_url}/tabs/{tab_id}/navigate",
        json={"url": search_url}
    )
    
    if response.status_code != 200:
        print(f"   ❌ 导航失败: {response.status_code}")
        return False
    
    print(f"   ✅ 已导航到: {search_url}")
    time.sleep(3)
    
    # 步骤 3: 查找直播间 URL
    print(f"\n📍 步骤 3: 查找直播间 URL...")
    
    js_script = """
    (function() {
        // 方法1: 查找所有包含 live.douyin.com 的链接
        const links = Array.from(document.querySelectorAll('a'));
        for (const link of links) {
            if (link.href && link.href.includes('live.douyin.com/') && /\\/\\d+/.test(link.href)) {
                return link.href.split('?')[0];
            }
        }
        
        // 方法2: 查找页面 HTML 中的直播间 URL
        const bodyText = document.body.innerHTML;
        const liveUrlMatch = bodyText.match(/https?:\\/\\/live\\.douyin\\.com\\/\\d+/);
        if (liveUrlMatch) {
            return liveUrlMatch[0];
        }
        
        return null;
    })();
    """
    
    response = session.post(
        f"{base_url}/tabs/{tab_id}/evaluate",
        json={"expression": js_script}
    )
    
    if response.status_code != 200:
        print(f"   ❌ 查找失败: {response.status_code}")
        return False
    
    live_url = response.json().get("result")
    
    if not live_url or not live_url.startswith("http"):
        print(f"   ❌ 未找到直播间 URL")
        print(f"   返回值: {live_url}")
        return False
    
    print(f"   ✅ 找到直播间 URL: {live_url}")
    
    # 步骤 4: 导航到直播间
    print(f"\n📍 步骤 4: 导航到直播间...")
    response = session.post(
        f"{base_url}/tabs/{tab_id}/navigate",
        json={"url": live_url}
    )
    
    if response.status_code != 200:
        print(f"   ❌ 导航失败: {response.status_code}")
        return False
    
    print(f"   ✅ 已导航到直播间")
    time.sleep(5)
    
    # 步骤 5: 验证是否在直播间
    print(f"\n📍 步骤 5: 验证是否在直播间...")
    response = session.get(f"{base_url}/tabs/{tab_id}/text")
    
    if response.status_code != 200:
        print(f"   ❌ 获取页面文本失败")
        return False
    
    page_data = response.json()
    current_url = page_data.get("url", "")
    page_text = page_data.get("text", "")
    
    print(f"   当前 URL: {current_url}")
    
    if "live.douyin.com" not in current_url:
        print(f"   ❌ 不在直播间页面")
        return False
    
    print(f"   ✅ 确认在直播间页面")
    
    # 步骤 6: 获取页面元素
    print(f"\n📍 步骤 6: 获取页面元素...")
    response = session.get(f"{base_url}/tabs/{tab_id}/snapshot")
    
    if response.status_code != 200:
        print(f"   ❌ 获取元素失败")
        return False
    
    snapshot = response.json()
    nodes = snapshot.get("nodes", [])
    
    print(f"   页面元素数量: {len(nodes)}")
    
    # 查找可交互元素
    interactive_elements = []
    for node in nodes:
        role = node.get("role", "")
        name = node.get("name", "")
        if role in ["button", "link", "textbox", "searchbox"]:
            interactive_elements.append({
                "ref": node.get("ref"),
                "role": role,
                "name": name
            })
    
    print(f"   可交互元素数量: {len(interactive_elements)}")
    
    if len(interactive_elements) > 0:
        print(f"   前 5 个可交互元素：")
        for elem in interactive_elements[:5]:
            print(f"      - {elem['role']}: {elem['name']}")
    
    # 步骤 7: 截图
    print(f"\n📍 步骤 7: 截图保存...")
    response = session.get(
        f"{base_url}/tabs/{tab_id}/screenshot",
        params={"quality": 80}
    )
    
    if response.status_code == 200:
        screenshot_data = response.json()
        if "base64" in screenshot_data:
            image_data = base64.b64decode(screenshot_data["base64"])
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_file = Path(f"data/screenshots/test_enter_{timestamp}.png")
            screenshot_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(screenshot_file, 'wb') as f:
                f.write(image_data)
            print(f"   ✅ 截图: {screenshot_file}")
    
    print("\n" + "="*70)
    print("✅ 测试完成！成功进入直播间")
    print("="*70)
    
    return True


if __name__ == "__main__":
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else "三两三居酒屋"
    success = test_enter_live_room(keyword)
    sys.exit(0 if success else 1)
