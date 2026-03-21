#!/usr/bin/env python3
"""
直接测试 find_live_room JavaScript
"""

import requests
import time


def test_find_live_url(keyword: str = "三两三居酒屋"):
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
    
    # 导航到搜索页面
    search_url = f"https://www.douyin.com/search/{keyword}?type=live"
    print(f"导航到: {search_url}")
    session.post(f"{base_url}/tabs/{tab_id}/navigate", json={"url": search_url})
    
    # 等待不同时间后测试
    for wait_time in [3, 5, 10, 15]:
        print(f"\n等待 {wait_time} 秒后测试...")
        time.sleep(wait_time if wait_time == 3 else wait_time - sum([3, 5, 10, 15][:([3, 5, 10, 15].index(wait_time))]))
        
        js_script = """
        (function() {
            // 方法1: 查找所有包含 live.douyin.com 的链接
            const links = Array.from(document.querySelectorAll('a'));
            const liveLinks = [];
            for (const link of links) {
                if (link.href && link.href.includes('live.douyin.com/') && /\\/\\d+/.test(link.href)) {
                    liveLinks.push(link.href.split('?')[0]);
                }
            }
            
            // 方法2: 查找页面 HTML 中的直播间 URL
            const bodyText = document.body.innerHTML;
            const matches = bodyText.match(/https?:\\/\\/live\\.douyin\\.com\\/\\d+/g);
            
            return {
                fromLinks: liveLinks.slice(0, 3),
                fromHTML: matches ? matches.slice(0, 3) : [],
                totalLinks: links.length,
                bodyLength: bodyText.length
            };
        })();
        """
        
        response = session.post(
            f"{base_url}/tabs/{tab_id}/evaluate",
            json={"expression": js_script}
        )
        
        if response.status_code == 200:
            result = response.json().get("result", {})
            print(f"  总链接数: {result.get('totalLinks')}")
            print(f"  HTML 长度: {result.get('bodyLength')}")
            print(f"  从 <a> 找到: {result.get('fromLinks')}")
            print(f"  从 HTML 找到: {result.get('fromHTML')}")
            
            if result.get('fromHTML'):
                print(f"\n✅ 找到直播间 URL: {result['fromHTML'][0]}")
                return result['fromHTML'][0]
    
    print("\n❌ 未找到直播间 URL")
    return None


if __name__ == "__main__":
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else "三两三居酒屋"
    test_find_live_url(keyword)
