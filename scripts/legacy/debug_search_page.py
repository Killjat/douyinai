#!/usr/bin/env python3
"""
调试搜索页面，查看页面内容
"""

import time
import requests
import json


def debug_search_page(keyword: str = "三两三居酒屋"):
    """调试搜索页面"""
    print(f"\n调试搜索页面：{keyword}")
    
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    # 连接到实例
    response = session.get(f"{base_url}/instances")
    instances = response.json()
    
    instance_id = None
    for inst in instances:
        if inst.get("status") == "running":
            instance_id = inst["id"]
            break
    
    if not instance_id:
        print("❌ 没有运行中的实例")
        return
    
    response = session.get(f"{base_url}/instances/{instance_id}/tabs")
    tabs = response.json()
    tab_id = tabs[0]["id"]
    
    print(f"实例: {instance_id}")
    print(f"标签页: {tab_id}")
    
    # 导航到搜索页面
    search_url = f"https://www.douyin.com/search/{keyword}?type=live"
    print(f"\n导航到: {search_url}")
    
    session.post(
        f"{base_url}/tabs/{tab_id}/navigate",
        json={"url": search_url}
    )
    
    # 等待页面加载并检查搜索结果
    print("\n等待搜索结果加载...")
    for i in range(10):
        time.sleep(2)
        
        response = session.get(f"{base_url}/tabs/{tab_id}/text")
        page_text = response.json().get('text', '')
        
        # 检查是否有搜索结果
        if keyword in page_text or "正在直播" in page_text or "直播中" in page_text:
            print(f"   ✅ 第 {i+1} 次检查：找到搜索结果")
            break
        else:
            print(f"   ⏳ 第 {i+1} 次检查：搜索结果未加载...")
    
    time.sleep(2)  # 额外等待
    
    # 获取页面文本
    print("\n=== 页面文本 ===")
    response = session.get(f"{base_url}/tabs/{tab_id}/text")
    page_data = response.json()
    
    print(f"URL: {page_data.get('url')}")
    print(f"标题: {page_data.get('title')}")
    print(f"\n页面文本（前 500 字符）:")
    print(page_data.get('text', '')[:500])
    
    # 获取页面元素
    print("\n=== 页面元素 ===")
    response = session.get(f"{base_url}/tabs/{tab_id}/snapshot")
    snapshot = response.json()
    nodes = snapshot.get("nodes", [])
    
    print(f"总元素数: {len(nodes)}")
    
    # 查找链接元素
    links = [n for n in nodes if n.get("role") == "link"]
    print(f"链接数: {len(links)}")
    
    print("\n前 10 个链接:")
    for i, link in enumerate(links[:10]):
        print(f"{i+1}. ref={link.get('ref')} name='{link.get('name')}'")
    
    # 使用 JavaScript 查找所有链接
    print("\n=== JavaScript 查找链接 ===")
    js_script = """
    (function() {
        const links = Array.from(document.querySelectorAll('a'));
        const results = [];
        
        for (const link of links) {
            if (link.href && link.href.includes('douyin.com')) {
                results.push({
                    href: link.href,
                    text: link.textContent.trim().substring(0, 30)
                });
            }
        }
        
        return results.slice(0, 20);
    })();
    """
    
    response = session.post(
        f"{base_url}/tabs/{tab_id}/evaluate",
        json={"expression": js_script}
    )
    
    if response.status_code == 200:
        links_data = response.json().get("result", [])
        print(f"找到 {len(links_data)} 个抖音链接:")
        for i, link in enumerate(links_data[:10]):
            print(f"{i+1}. {link.get('href')}")
            print(f"   文本: {link.get('text')}")
    
    # 查找 live.douyin.com 链接
    print("\n=== 查找直播间链接 ===")
    js_script = """
    (function() {
        // 方法1: 查找 a 标签
        const links = Array.from(document.querySelectorAll('a'));
        const liveLinks = [];
        
        for (const link of links) {
            if (link.href && link.href.includes('live.douyin.com')) {
                liveLinks.push(link.href);
            }
        }
        
        // 方法2: 在 HTML 中搜索
        const bodyHTML = document.body.innerHTML;
        const matches = bodyHTML.match(/https?:\\/\\/live\\.douyin\\.com\\/\\d+/g);
        
        return {
            fromLinks: liveLinks,
            fromHTML: matches ? matches.slice(0, 5) : []
        };
    })();
    """
    
    response = session.post(
        f"{base_url}/tabs/{tab_id}/evaluate",
        json={"expression": js_script}
    )
    
    if response.status_code == 200:
        result = response.json().get("result", {})
        print(f"从 <a> 标签找到: {result.get('fromLinks', [])}")
        print(f"从 HTML 找到: {result.get('fromHTML', [])}")


if __name__ == "__main__":
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else "三两三居酒屋"
    debug_search_page(keyword)
