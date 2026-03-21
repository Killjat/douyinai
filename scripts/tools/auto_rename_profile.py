#!/usr/bin/env python3
"""
自动获取抖音账号信息并重命名 Profile
"""

import requests
import time
import re


def get_douyin_account_name():
    """从登录的抖音页面获取账号名称"""
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    print("\n" + "="*70)
    print("自动获取抖音账号信息")
    print("="*70)
    
    # 1. 查找 douyin_uploader profile
    response = session.get(f"{base_url}/profiles")
    if response.status_code != 200:
        print("❌ 无法获取 profile 列表")
        return None
    
    profiles = response.json()
    target_profile = None
    for prof in profiles:
        if prof.get("name") == "douyin_uploader":
            target_profile = prof
            break
    
    if not target_profile:
        print("❌ 未找到 douyin_uploader profile")
        return None
    
    profile_id = target_profile["id"]
    print(f"\n✅ 找到 profile: {profile_id}")
    
    # 2. 创建实例
    print(f"\n🔗 创建浏览器实例...")
    response = session.post(
        f"{base_url}/instances/launch",
        json={"name": "douyin_uploader", "headless": True},
        timeout=15
    )
    
    if response.status_code not in [200, 201, 409]:
        print(f"❌ 创建实例失败: {response.status_code}")
        return None
    
    # 如果是 409，查找已有实例
    if response.status_code == 409:
        print(f"   ℹ️  实例已存在，查找中...")
        instances_response = session.get(f"{base_url}/instances")
        instances = instances_response.json()
        instance_id = None
        for inst in instances:
            if inst.get("profileName") == "douyin_uploader" and inst.get("status") == "running":
                instance_id = inst["id"]
                break
        if not instance_id:
            print(f"❌ 未找到运行中的实例")
            return None
    else:
        instance_id = response.json()["id"]
    
    print(f"   ✅ 实例: {instance_id}")
    time.sleep(3)
    
    # 3. 获取标签页
    response = session.get(f"{base_url}/instances/{instance_id}/tabs")
    if response.status_code != 200:
        print(f"❌ 无法获取标签页")
        return None
    
    tabs = response.json()
    if not tabs or len(tabs) == 0:
        print(f"❌ 没有标签页")
        return None
    
    tab_id = tabs[0]["id"]
    print(f"   ✅ 标签页: {tab_id}")
    
    # 4. 导航到抖音首页
    print(f"\n🌐 导航到抖音首页...")
    session.post(
        f"{base_url}/tabs/{tab_id}/navigate",
        json={"url": "https://www.douyin.com/"},
        timeout=15
    )
    time.sleep(3)
    
    # 5. 获取页面文本，查找用户名
    print(f"\n🔍 查找账号信息...")
    response = session.get(f"{base_url}/tabs/{tab_id}/text")
    if response.status_code != 200:
        print(f"❌ 无法获取页面文本")
        return None
    
    page_data = response.json()
    page_text = page_data.get("text", "")
    
    # 6. 尝试从页面元素中获取用户名
    response = session.get(f"{base_url}/tabs/{tab_id}/snapshot")
    if response.status_code == 200:
        snapshot = response.json()
        nodes = snapshot.get("nodes", [])
        
        # 查找可能包含用户名的元素
        # 通常在右上角的用户信息区域
        for node in nodes:
            name = node.get("name", "")
            role = node.get("role", "")
            
            # 查找链接或按钮，名称可能是用户昵称
            if role in ["link", "button"] and name and len(name) > 0:
                # 排除常见的导航文字
                exclude_words = ["首页", "推荐", "关注", "朋友", "我的", "消息", "搜索", 
                                "登录", "注册", "下载", "客户端", "帮助", "反馈",
                                "直播", "视频", "热点", "同城", "发布"]
                
                if name not in exclude_words and not any(word in name for word in exclude_words):
                    # 可能是用户名
                    if 2 <= len(name) <= 20:  # 合理的用户名长度
                        print(f"   🎯 可能的用户名: {name}")
    
    # 7. 使用 JavaScript 获取用户信息
    print(f"\n🔍 使用 JavaScript 查找用户信息...")
    js_script = """
    (function() {
        // 方法1: 查找用户头像或用户名元素
        const userElements = document.querySelectorAll('[class*="user"], [class*="avatar"], [class*="nickname"]');
        for (const el of userElements) {
            const text = el.textContent.trim();
            if (text && text.length > 0 && text.length < 20) {
                return text;
            }
        }
        
        // 方法2: 查找右上角的用户信息
        const headerUser = document.querySelector('header [class*="user"]');
        if (headerUser) {
            return headerUser.textContent.trim();
        }
        
        // 方法3: 从 localStorage 或 sessionStorage 获取
        try {
            const userInfo = localStorage.getItem('userInfo') || sessionStorage.getItem('userInfo');
            if (userInfo) {
                const data = JSON.parse(userInfo);
                if (data.nickname) return data.nickname;
                if (data.name) return data.name;
            }
        } catch(e) {}
        
        return null;
    })();
    """
    
    response = session.post(
        f"{base_url}/tabs/{tab_id}/evaluate",
        json={"expression": js_script},
        timeout=10
    )
    
    account_name = None
    if response.status_code == 200:
        result = response.json().get("result")
        if result and isinstance(result, str) and len(result) > 0:
            account_name = result
            print(f"   ✅ 找到账号名称: {account_name}")
    
    # 8. 停止实例
    print(f"\n🧹 清理实例...")
    try:
        session.post(f"{base_url}/instances/{instance_id}/stop", timeout=10)
        print(f"   ✅ 实例已停止")
    except:
        pass
    
    return account_name


def rename_profile(old_name: str, new_name: str):
    """重命名 profile"""
    base_url = "http://localhost:9867"
    session = requests.Session()
    
    # 获取 profile ID
    response = session.get(f"{base_url}/profiles")
    if response.status_code != 200:
        return False
    
    profiles = response.json()
    profile_id = None
    for prof in profiles:
        if prof.get("name") == old_name:
            profile_id = prof["id"]
            break
    
    if not profile_id:
        print(f"❌ 未找到 profile: {old_name}")
        return False
    
    # 重命名
    try:
        response = session.patch(
            f"{base_url}/profiles/{profile_id}",
            json={"name": new_name},
            timeout=10
        )
        
        if response.status_code == 200:
            return True
        else:
            print(f"❌ 重命名失败: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 重命名异常: {e}")
        return False


def main():
    # 1. 获取账号名称
    account_name = get_douyin_account_name()
    
    if not account_name:
        print("\n" + "="*70)
        print("⚠️  无法自动获取账号名称")
        print("="*70)
        print("\n请手动输入抖音账号名称:")
        account_name = input("账号名称: ").strip()
        
        if not account_name:
            print("❌ 未输入账号名称")
            return
    
    # 2. 重命名 profile
    new_profile_name = f"douyin_{account_name}"
    
    print("\n" + "="*70)
    print("重命名 Profile")
    print("="*70)
    print(f"\n当前名称: douyin_uploader")
    print(f"新名称: {new_profile_name}")
    
    confirm = input(f"\n确认重命名？(y/N): ")
    if confirm.lower() != 'y':
        print("❌ 取消重命名")
        return
    
    success = rename_profile("douyin_uploader", new_profile_name)
    
    if success:
        print("\n" + "="*70)
        print("✅ 重命名成功！")
        print("="*70)
        print(f"\n现在可以使用:")
        print(f"  python3 cli.py chat 钢铁猫 --account {account_name}")
        print(f"  python3 cli.py upload video.mp4 --account {account_name}")
        print(f"\n或者将默认账号改为: {account_name}")
    else:
        print("\n❌ 重命名失败")


if __name__ == "__main__":
    main()
