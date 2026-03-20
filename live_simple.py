#!/usr/bin/env python3
"""
简化版直播间互动 - 直接使用已有实例
"""

import time
import json
import requests
import random
from pathlib import Path
from datetime import datetime
from openai import OpenAI


def main():
    """主函数"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv(override=True)
    
    print("="*70)
    print("抖音直播间互动工具 - 简化版")
    print("="*70)
    
    # 获取 API Key
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        print("❌ 未设置 DEEPSEEK_API_KEY")
        return
    
    # 初始化
    base_url = "http://localhost:9867"
    session = requests.Session()
    deepseek = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
    
    # 连接到已有实例
    print("\n🔗 连接到 PinchTab...")
    try:
        response = session.get(f"{base_url}/instances", timeout=5)
        instances = response.json()
        
        # 找到 douyin_uploader 实例
        instance_id = None
        for inst in instances:
            if inst.get("profileName") == "douyin_uploader":
                instance_id = inst["id"]
                print(f"   ✅ 找到实例: {instance_id}")
                break
        
        if not instance_id:
            print("   ❌ 未找到 douyin_uploader 实例")
            print("   💡 请先运行 main.py 登录")
            return
        
        # 获取标签页
        response = session.get(f"{base_url}/instances/{instance_id}/tabs", timeout=15)
        tabs = response.json()
        
        if not tabs:
            print("   ❌ 没有标签页")
            return
        
        tab_id = tabs[0]["id"]
        print(f"   ✅ 标签页: {tab_id}")
        
    except Exception as e:
        print(f"   ❌ 连接失败: {e}")
        return
    
    # 导航到抖音首页
    print("\n🌐 导航到抖音首页...")
    try:
        # 先检查当前页面
        response = session.get(f"{base_url}/tabs/{tab_id}/text", timeout=10)
        current_url = response.json().get("url", "")
        print(f"   📍 当前页面: {current_url}")
        
        # 如果不在抖音首页，就导航过去
        if "www.douyin.com" not in current_url or "creator.douyin.com" in current_url:
            print("   🔄 导航到抖音首页...")
            response = session.post(
                f"{base_url}/tabs/{tab_id}/navigate",
                json={"url": "https://www.douyin.com/"},
                timeout=15
            )
            print("   ⏳ 等待页面加载...")
            time.sleep(5)
            print("   ✅ 已到达抖音首页")
        else:
            print("   ✅ 已在抖音首页")
            
    except Exception as e:
        print(f"   ⚠️  导航失败: {e}")
        print("   💡 请手动在浏览器中打开 douyin.com")
        input("   打开后按回车继续...")
    
    # 开始刷视频
    print("\n📱 开始刷视频（30秒测试）...")
    
    stats = {
        "videos": 0,
        "live_rooms": 0,
        "messages": 0
    }
    
    start_time = time.time()
    
    try:
        while time.time() - start_time < 30:
            stats["videos"] += 1
            print(f"\n   📹 视频 #{stats['videos']}")
            
            # 获取页面状态
            try:
                response = session.get(f"{base_url}/tabs/{tab_id}/text", timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    url = data.get("url", "")
                    text = data.get("text", "")
                    
                    # 检查是否进入直播间
                    if "live" in url.lower() or any(kw in text for kw in ["直播中", "在线观众"]):
                        print("   🎥 检测到直播间！")
                        stats["live_rooms"] += 1
                        
                        # 简单检查欢迎语
                        if any(kw in text for kw in ["欢迎", "感谢", "来了"]):
                            print("   👋 检测到欢迎语！")
                            print("   💬 发送回复: 谢谢主播！")
                            stats["messages"] += 1
                            
                            # 这里可以添加实际发送消息的代码
                            time.sleep(3)
                        
                        # 退出直播间
                        print("   ⬅️  退出直播间")
                        session.post(
                            f"{base_url}/tabs/{tab_id}/action",
                            json={"kind": "evaluate", "script": "window.history.back()"},
                            timeout=5
                        )
                        time.sleep(2)
                        continue
            except:
                pass
            
            # 观看视频
            watch_time = random.randint(2, 4)
            print(f"   ⏱️  观看 {watch_time} 秒...")
            time.sleep(watch_time)
            
            # 滑动到下一个视频
            print("   👆 滑动...")
            try:
                session.post(
                    f"{base_url}/tabs/{tab_id}/action",
                    json={"kind": "evaluate", "script": "window.scrollBy(0, window.innerHeight)"},
                    timeout=5
                )
            except:
                pass
            
            time.sleep(1)
        
        print(f"\n✅ 测试完成！")
        print(f"\n📊 统计：")
        print(f"   观看视频: {stats['videos']}")
        print(f"   进入直播间: {stats['live_rooms']}")
        print(f"   发送消息: {stats['messages']}")
        
    except KeyboardInterrupt:
        print("\n\n👋 用户退出")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
