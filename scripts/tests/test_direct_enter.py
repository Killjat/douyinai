#!/usr/bin/env python3
"""
直接进入已知的直播间 URL
测试能否找到聊天输入框
"""

import requests
import time
import base64
from pathlib import Path
from datetime import datetime


def test_direct_enter(live_url: str = "https://live.douyin.com/866607345209"):
    print(f"\n直接进入直播间: {live_url}\n")
    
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
    
    print(f"实例: {instance_id}, 标签页: {tab_id}\n")
    
    # 导航到直播间
    print("导航到直播间...")
    session.post(f"{base_url}/tabs/{tab_id}/navigate", json={"url": live_url})
    time.sleep(5)
    
    # 获取页面状态
    print("\n=== 页面状态 ===")
    response = session.get(f"{base_url}/tabs/{tab_id}/text")
    page_data = response.json()
    
    print(f"URL: {page_data.get('url')}")
    print(f"标题: {page_data.get('title')}")
    print(f"页面文本长度: {len(page_data.get('text', ''))}")
    
    # 获取元素
    print("\n=== 页面元素 ===")
    response = session.get(f"{base_url}/tabs/{tab_id}/snapshot")
    snapshot = response.json()
    nodes = snapshot.get("nodes", [])
    
    print(f"总元素数: {len(nodes)}")
    
    # 查找输入框
    textboxes = [n for n in nodes if n.get("role") in ["textbox", "searchbox"]]
    print(f"输入框数量: {len(textboxes)}")
    
    if textboxes:
        print("\n找到的输入框:")
        for i, tb in enumerate(textboxes):
            print(f"  {i+1}. ref={tb.get('ref')} name='{tb.get('name')}' value='{tb.get('value')}'")
    
    # 使用 JavaScript 查找输入框
    print("\n=== JavaScript 查找输入框 ===")
    js_script = """
    (function() {
        const inputs = Array.from(document.querySelectorAll('input, textarea, [contenteditable="true"]'));
        const results = [];
        
        for (const input of inputs) {
            const placeholder = input.placeholder || input.getAttribute('placeholder') || '';
            const ariaLabel = input.getAttribute('aria-label') || '';
            const className = input.className || '';
            const id = input.id || '';
            
            results.push({
                tag: input.tagName,
                type: input.type || 'text',
                placeholder: placeholder.substring(0, 50),
                ariaLabel: ariaLabel.substring(0, 50),
                id: id.substring(0, 50),
                visible: input.offsetParent !== null,
                rect: input.getBoundingClientRect()
            });
        }
        
        return {
            total: results.length,
            inputs: results.slice(0, 10)
        };
    })();
    """
    
    response = session.post(
        f"{base_url}/tabs/{tab_id}/evaluate",
        json={"expression": js_script}
    )
    
    if response.status_code == 200:
        result = response.json().get("result", {})
        print(f"找到 {result.get('total')} 个输入元素:")
        for i, inp in enumerate(result.get('inputs', [])):
            print(f"  {i+1}. {inp['tag']} type={inp['type']} visible={inp['visible']}")
            if inp['placeholder']:
                print(f"     placeholder: {inp['placeholder']}")
            if inp['ariaLabel']:
                print(f"     aria-label: {inp['ariaLabel']}")
    
    # 截图
    print("\n=== 截图 ===")
    response = session.get(f"{base_url}/tabs/{tab_id}/screenshot", params={"quality": 80})
    if response.status_code == 200:
        screenshot_data = response.json()
        if "base64" in screenshot_data:
            image_data = base64.b64decode(screenshot_data["base64"])
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_file = Path(f"data/screenshots/direct_enter_{timestamp}.png")
            screenshot_file.parent.mkdir(parents=True, exist_ok=True)
            with open(screenshot_file, 'wb') as f:
                f.write(image_data)
            print(f"截图: {screenshot_file}")


if __name__ == "__main__":
    import sys
    live_url = sys.argv[1] if len(sys.argv) > 1 else "https://live.douyin.com/866607345209"
    test_direct_enter(live_url)
