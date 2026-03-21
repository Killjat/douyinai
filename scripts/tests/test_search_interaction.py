#!/usr/bin/env python3
"""
测试搜索页面交互
尝试不同的方法来触发搜索结果加载
"""

import time
import requests
import base64
from pathlib import Path
from datetime import datetime


def test_search_interaction(keyword: str = "三两三居酒屋"):
    """测试搜索交互"""
    print(f"\n测试搜索交互：{keyword}")
    
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    # 连接
    response = session.get(f"{base_url}/instances")
    instances = response.json()
    
    instance_id = None
    for inst in instances:
        if inst.get("status") == "running":
            instance_id = inst["id"]
            break
    
    response = session.get(f"{base_url}/instances/{instance_id}/tabs")
    tabs = response.json()
    tab_id = tabs[0]["id"]
    
    print(f"实例: {instance_id}, 标签页: {tab_id}")
    
    # 方法 1: 直接导航到搜索 URL
    print("\n=== 方法 1: 直接导航 ===")
    search_url = f"https://www.douyin.com/search/{keyword}?type=live"
    session.post(f"{base_url}/tabs/{tab_id}/navigate", json={"url": search_url})
    time.sleep(5)
    
    response = session.get(f"{base_url}/tabs/{tab_id}/text")
    text = response.json().get('text', '')
    print(f"页面文本长度: {len(text)}")
    print(f"是否包含关键词: {keyword in text}")
    print(f"是否包含'直播中': {'直播中' in text}")
    
    # 截图
    response = session.get(f"{base_url}/tabs/{tab_id}/screenshot", params={"quality": 80})
    if response.status_code == 200:
        screenshot_data = response.json()
        if "base64" in screenshot_data:
            image_data = base64.b64decode(screenshot_data["base64"])
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_file = Path(f"data/screenshots/search_method1_{timestamp}.png")
            screenshot_file.parent.mkdir(parents=True, exist_ok=True)
            with open(screenshot_file, 'wb') as f:
                f.write(image_data)
            print(f"截图: {screenshot_file}")
    
    # 方法 2: 先到首页，再搜索
    print("\n=== 方法 2: 从首页搜索 ===")
    session.post(f"{base_url}/tabs/{tab_id}/navigate", json={"url": "https://www.douyin.com/"})
    time.sleep(3)
    
    # 点击搜索框
    response = session.get(f"{base_url}/tabs/{tab_id}/snapshot")
    nodes = response.json().get("nodes", [])
    
    search_box = None
    for node in nodes:
        if node.get("role") == "textbox" and "搜索" in node.get("name", ""):
            search_box = node.get("ref")
            break
    
    if search_box:
        print(f"找到搜索框: {search_box}")
        
        # 点击搜索框
        session.post(f"{base_url}/tabs/{tab_id}/action", json={
            "action": "click",
            "ref": search_box
        })
        time.sleep(1)
        
        # 输入关键词
        session.post(f"{base_url}/tabs/{tab_id}/action", json={
            "action": "type",
            "ref": search_box,
            "text": keyword
        })
        time.sleep(1)
        
        # 按 Enter
        session.post(f"{base_url}/tabs/{tab_id}/action", json={
            "action": "press",
            "key": "Enter"
        })
        time.sleep(5)
        
        response = session.get(f"{base_url}/tabs/{tab_id}/text")
        text = response.json().get('text', '')
        print(f"页面文本长度: {len(text)}")
        print(f"是否包含关键词: {keyword in text}")
        
        # 截图
        response = session.get(f"{base_url}/tabs/{tab_id}/screenshot", params={"quality": 80})
        if response.status_code == 200:
            screenshot_data = response.json()
            if "base64" in screenshot_data:
                image_data = base64.b64decode(screenshot_data["base64"])
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                screenshot_file = Path(f"data/screenshots/search_method2_{timestamp}.png")
                screenshot_file.parent.mkdir(parents=True, exist_ok=True)
                with open(screenshot_file, 'wb') as f:
                    f.write(image_data)
                print(f"截图: {screenshot_file}")
    else:
        print("未找到搜索框")
    
    # 方法 3: 使用 JavaScript 触发搜索
    print("\n=== 方法 3: JavaScript 触发 ===")
    search_url = f"https://www.douyin.com/search/{keyword}?type=live"
    session.post(f"{base_url}/tabs/{tab_id}/navigate", json={"url": search_url})
    time.sleep(3)
    
    # 尝试滚动页面
    js_script = "window.scrollTo(0, 500);"
    session.post(f"{base_url}/tabs/{tab_id}/evaluate", json={"expression": js_script})
    time.sleep(2)
    
    response = session.get(f"{base_url}/tabs/{tab_id}/text")
    text = response.json().get('text', '')
    print(f"滚动后页面文本长度: {len(text)}")
    print(f"是否包含关键词: {keyword in text}")
    
    # 截图
    response = session.get(f"{base_url}/tabs/{tab_id}/screenshot", params={"quality": 80})
    if response.status_code == 200:
        screenshot_data = response.json()
        if "base64" in screenshot_data:
            image_data = base64.b64decode(screenshot_data["base64"])
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_file = Path(f"data/screenshots/search_method3_{timestamp}.png")
            screenshot_file.parent.mkdir(parents=True, exist_ok=True)
            with open(screenshot_file, 'wb') as f:
                f.write(image_data)
            print(f"截图: {screenshot_file}")


if __name__ == "__main__":
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else "三两三居酒屋"
    test_search_interaction(keyword)
