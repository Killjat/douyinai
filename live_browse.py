#!/usr/bin/env python3
"""
抖音直播间互动 - 正确流程版本
1. 登录抖音账号
2. 在首页搜索主播名字
3. 找到直播间 URL 并进入
4. 发送消息
"""

import time
import json
import requests
from pathlib import Path
from datetime import datetime
from urllib.parse import quote


def send_message_to_live(session, base_url, tab_id, message):
    """发送消息到直播间"""
    print(f"      🤖 准备发送: '{message}'")
    
    try:
        # 获取页面元素
        response = session.get(f"{base_url}/tabs/{tab_id}/snapshot", timeout=10)
        if response.status_code != 200:
            print(f"      ⚠️  无法获取页面元素")
            return False
        
        snapshot = response.json()
        nodes = snapshot.get("nodes", [])
        
        # 查找输入框
        input_ref = None
        for node in nodes:
            role = node.get("role", "").lower()
            name = node.get("name", "")
            
            if role in ["textbox", "searchbox"] or "输入" in name or "评论" in name or "说点什么" in name:
                if "搜索" not in name:  # 排除搜索框
                    input_ref = node.get("ref")
                    print(f"      🎯 找到输入框: {input_ref}")
                    break
        
        if not input_ref:
            print(f"      ⚠️  未找到输入框")
            return False
        
        # 点击输入框
        session.post(
            f"{base_url}/tabs/{tab_id}/action",
            json={"kind": "click", "ref": input_ref},
            timeout=5
        )
        time.sleep(0.5)
        
        # 输入消息
        session.post(
            f"{base_url}/tabs/{tab_id}/action",
            json={"kind": "type", "ref": input_ref, "text": message},
            timeout=5
        )
        time.sleep(0.5)
        
        # 发送
        session.post(
            f"{base_url}/tabs/{tab_id}/action",
            json={"kind": "press", "key": "Enter"},
            timeout=5
        )
        
        print(f"      ✅ 消息已发送！")
        return True
        
    except Exception as e:
        print(f"      ❌ 发送失败: {e}")
        return False


def main():
    """主函数"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv(override=True)
    
    print("="*70)
    print("抖音直播间互动工具 - 正确流程版")
    print("="*70)
    print("\n流程：")
    print("1. 登录抖音账号")
    print("2. 在首页搜索主播名字")
    print("3. 找到直播间 URL 并进入")
    print("4. 发送消息")
    print("="*70)
    
    # 初始化
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    print("\n🔗 连接到 PinchTab...")
    try:
        response = session.get(f"{base_url}/instances", timeout=5)
        instances = response.json()
        
        instance_id = None
        instance_status = None
        
        # 查找 douyin_uploader 实例
        for inst in instances:
            if inst.get("profileName") == "douyin_uploader":
                instance_id = inst["id"]
                instance_status = inst.get("status", "unknown")
                print(f"   找到实例: {instance_id} (状态: {instance_status})")
                break
        
        # 如果实例不存在或状态异常，创建新的
        if not instance_id or instance_status in ["stopped", "stopping", "error"]:
            if instance_id:
                print(f"   ⚠️  实例状态异常: {instance_status}，将创建新实例")
            else:
                print(f"   未找到实例，将创建新实例")
            
            # 创建新实例
            try:
                print(f"   🆕 创建新实例...")
                response = session.post(
                    f"{base_url}/instances/launch",
                    json={"name": "douyin_uploader", "headless": False},
                    timeout=15
                )
                if response.status_code in [200, 201]:
                    instance_id = response.json()["id"]
                    instance_status = "running"
                    print(f"   ✅ 新实例: {instance_id}")
                    time.sleep(5)  # 等待实例启动
                else:
                    print(f"   ❌ 创建实例失败: HTTP {response.status_code}")
                    print(f"   响应: {response.text[:300]}")
                    return
            except Exception as e:
                print(f"   ❌ 创建实例异常: {e}")
                return
        
        # 验证实例健康状态
        print(f"   🔍 验证实例健康状态...")
        response = session.get(f"{base_url}/instances/{instance_id}/tabs", timeout=15)
        
        if response.status_code != 200:
            print(f"   ❌ 实例不健康: HTTP {response.status_code}")
            print(f"   💡 请运行: python3 diagnose.py 清理问题实例")
            return
        
        tabs = response.json()
        
        if not tabs or len(tabs) == 0:
            print("   ❌ 没有标签页")
            return
        
        tab_id = tabs[0]["id"]
        print(f"   ✅ 标签页: {tab_id}")
        
    except Exception as e:
        print(f"   ❌ 连接失败: {e}")
        return
    
    # 步骤 1: 导航到抖音首页
    print(f"\n🌐 步骤 1: 导航到抖音首页...")
    
    try:
        response = session.post(
            f"{base_url}/tabs/{tab_id}/navigate",
            json={"url": "https://www.douyin.com/"},
            timeout=15
        )
        print("   ⏳ 等待页面加载...")
        time.sleep(5)
        print("   ✅ 已到达抖音首页")
    except Exception as e:
        print(f"   ⚠️  导航失败: {e}")
        return
    
    # 步骤 2: 在首页搜索主播名字
    keyword = input("\n   请输入主播名字（如：喜宝）: ").strip()
    if not keyword:
        keyword = "喜宝"
    
    print(f"\n🔍 步骤 2: 搜索主播 '{keyword}'...")
    
    # 使用搜索 URL（直接导航到搜索结果页）
    from urllib.parse import quote
    search_url = f"https://www.douyin.com/search/{quote(keyword)}?type=live"
    print(f"   URL: {search_url}")
    
    try:
        response = session.post(
            f"{base_url}/tabs/{tab_id}/navigate",
            json={"url": search_url},
            timeout=15
        )
        print("   ⏳ 等待搜索结果加载...")
        time.sleep(8)
        print("   ✅ 搜索结果已加载")
    except Exception as e:
        print(f"   ⚠️  搜索失败: {e}")
        return
    
    # 步骤 3: 找到直播间链接
    print(f"\n📍 步骤 3: 查找 '{keyword}' 的直播间...")
    
    try:
        print(f"   🔍 获取页面信息...")
        
        # 获取页面快照
        response = session.get(f"{base_url}/tabs/{tab_id}/snapshot", timeout=10)
        if response.status_code != 200:
            print(f"   ⚠️  无法获取页面")
            return
        
        snapshot = response.json()
        nodes = snapshot.get("nodes", [])
        
        print(f"   📋 找到 {len(nodes)} 个页面元素")
        
        # 查找包含关键词的直播间链接
        target_ref = None
        target_name = None
        
        for node in nodes:
            role = node.get("role", "")
            name = node.get("name", "")
            ref = node.get("ref", "")
            
            # 查找链接，并且名字包含关键词或"直播"
            if role == "link" and ref and name:
                if keyword in name or "直播" in name:
                    target_ref = ref
                    target_name = name
                    print(f"   ✅ 找到直播间: {name}")
                    break
        
        if not target_ref:
            print(f"   ⚠️  未找到 '{keyword}' 的直播间")
            print(f"   💡 可能主播不在线，或搜索结果中没有直播间")
            return
        
        # 步骤 4: 点击进入直播间
        print(f"\n🎯 步骤 4: 点击进入直播间...")
        print(f"   点击: {target_name}")
        
        session.post(
            f"{base_url}/tabs/{tab_id}/action",
            json={"kind": "click", "ref": target_ref},
            timeout=5
        )
        
        print("   ⏳ 等待直播间加载...")
        time.sleep(5)
        
        # 验证是否真的进入了直播间
        response = session.get(f"{base_url}/tabs/{tab_id}/text", timeout=5)
        if response.status_code == 200:
            data = response.json()
            current_url = data.get("url", "")
            print(f"   当前 URL: {current_url}")
            
            # 检查 URL 是否是真正的直播间
            if current_url.startswith("https://live.douyin.com/") and "search" not in current_url:
                print(f"   ✅ 成功进入直播间！")
                
                # 截图证明进入了直播间
                print("   📸 截图保存...")
                try:
                    screenshot_response = session.get(
                        f"{base_url}/tabs/{tab_id}/screenshot",
                        params={"quality": 80},
                        timeout=10
                    )
                    if screenshot_response.status_code == 200:
                        import base64
                        screenshot_data = screenshot_response.json()
                        if "base64" in screenshot_data:
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            screenshot_file = Path(f"data/screenshots/live_{timestamp}.png")
                            screenshot_file.parent.mkdir(parents=True, exist_ok=True)
                            
                            image_data = base64.b64decode(screenshot_data["base64"])
                            with open(screenshot_file, 'wb') as f:
                                f.write(image_data)
                            print(f"   ✅ 截图: {screenshot_file}")
                except:
                    pass
                
                # 步骤 5: 发送消息
                print(f"\n💬 步骤 5: 发送消息 'hello 我是ai'...")
                
                message = "hello 我是ai"
                
                if send_message_to_live(session, base_url, tab_id, message):
                    # 发送后截图
                    time.sleep(2)
                    try:
                        screenshot_response = session.get(
                            f"{base_url}/tabs/{tab_id}/screenshot",
                            params={"quality": 80},
                            timeout=10
                        )
                        if screenshot_response.status_code == 200:
                            import base64
                            screenshot_data = screenshot_response.json()
                            if "base64" in screenshot_data:
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                screenshot_file = Path(f"data/screenshots/sent_{timestamp}.png")
                                screenshot_file.parent.mkdir(parents=True, exist_ok=True)
                                
                                image_data = base64.b64decode(screenshot_data["base64"])
                                with open(screenshot_file, 'wb') as f:
                                    f.write(image_data)
                                print(f"   ✅ 发送截图: {screenshot_file}")
                    except:
                        pass
                    
                    print(f"\n✅ 完成！成功进入直播间并发送消息")
                else:
                    print(f"\n⚠️  消息发送失败")
            else:
                print(f"   ❌ 未进入直播间")
                print(f"   💡 可能点击无效或页面加载问题")
        else:
            print(f"   ⚠️  无法验证 URL")
            
    except Exception as e:
        print(f"   ⚠️  操作失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
