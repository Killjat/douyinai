#!/usr/bin/env python3
"""
抖音直播间互动功能
功能：刷短视频 → 识别直播间 → 检测欢迎语 → 自动回复
"""

import time
import json
import requests
from pathlib import Path
from datetime import datetime
from openai import OpenAI


class LiveInteraction:
    """直播间互动客户端"""
    
    def __init__(self, deepseek_api_key, pinchtab_base_url="http://localhost:9867"):
        self.pinchtab_base_url = pinchtab_base_url
        self.pinchtab_session = requests.Session()
        self.instance_id = None
        self.tab_id = None
        
        # DeepSeek 客户端（AI 大脑）
        self.deepseek = OpenAI(
            api_key=deepseek_api_key,
            base_url="https://api.deepseek.com"
        )
        
        # 对话历史
        self.conversation_history = []
        self.conversation_file = None
        
        # 统计数据
        self.stats = {
            "videos_watched": 0,
            "live_rooms_entered": 0,
            "welcomes_detected": 0,
            "messages_sent": 0,
            "errors": 0
        }
    
    def connect_to_pinchtab(self, profile_name="douyin_browser"):
        """连接到 PinchTab 实例（如果不存在则创建新的）"""
        print("\n🔗 连接到 PinchTab...")
        
        # 检查服务是否运行
        try:
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/health",
                timeout=2
            )
            print("   ✅ PinchTab 服务已运行")
        except:
            print("   ❌ PinchTab 服务未运行，请先启动")
            return False
        
        # 获取现有实例
        response = self.pinchtab_session.get(
            f"{self.pinchtab_base_url}/instances",
            timeout=5
        )
        instances = response.json()
        
        # 查找是否已存在该 profile
        for inst in instances:
            if inst.get("profileName") == profile_name:
                self.instance_id = inst['id']
                print(f"   ✅ 找到已存在的实例: {self.instance_id}")
                print(f"      Profile: {profile_name}")
                break
        
        # 如果不存在，创建新实例
        if not self.instance_id:
            print(f"   🆕 创建新实例: {profile_name}")
            print(f"      这是一个独立的浏览器实例，用于刷视频")
            
            try:
                response = self.pinchtab_session.post(
                    f"{self.pinchtab_base_url}/instances/launch",
                    json={
                        "name": profile_name,
                        "headless": False
                    },
                    timeout=15
                )
                
                if response.status_code in [200, 201]:
                    self.instance_id = response.json()["id"]
                    print(f"   ✅ 实例创建成功: {self.instance_id}")
                    print(f"   ⏳ 等待浏览器启动...")
                    import time
                    time.sleep(3)
                else:
                    print(f"   ❌ 创建实例失败: {response.status_code}")
                    print(f"      响应: {response.text}")
                    return False
            except Exception as e:
                print(f"   ❌ 创建实例异常: {e}")
                return False
        
        # 获取或创建标签页
        try:
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/instances/{self.instance_id}/tabs",
                timeout=15
            )
            
            if response.status_code == 200:
                tabs = response.json()
                
                if tabs and len(tabs) > 0:
                    self.tab_id = tabs[0]["id"]
                    print(f"   ✅ 使用已存在的标签页: {self.tab_id}")
                else:
                    print(f"   🆕 创建新标签页...")
                    response = self.pinchtab_session.post(
                        f"{self.pinchtab_base_url}/instances/{self.instance_id}/tabs/open",
                        json={"url": "about:blank"},
                        timeout=10
                    )
                    if response.status_code == 200:
                        self.tab_id = response.json()["id"]
                        print(f"   ✅ 标签页创建成功: {self.tab_id}")
                    else:
                        print(f"   ❌ 创建标签页失败: {response.status_code}")
                        return False
            else:
                print(f"   ❌ 获取标签页失败: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"   ❌ 获取/创建标签页异常: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        return True
    
    def copy_login_from_saved_session(self):
        """从保存的会话文件复制登录状态"""
        print("\n🍪 加载登录状态...")
        
        cookies_file = Path("data/sessions/douyin_cookies.json")
        
        if not cookies_file.exists():
            print("   ⚠️  未找到保存的登录状态")
            print("   💡 请先运行 main.py 登录抖音")
            return False
        
        try:
            # 加载保存的 Cookie
            import json
            with open(cookies_file, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            
            cookies = session_data.get("cookies", [])
            print(f"   📦 找到 {len(cookies)} 个 Cookie")
            
            # 先导航到抖音（必须在同域名下才能设置 Cookie）
            print("   🌐 导航到抖音...")
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/navigate",
                json={"url": "https://www.douyin.com/"},
                timeout=15
            )
            
            if response.status_code != 200:
                print(f"   ⚠️  导航失败: {response.status_code}")
                return False
            
            print("   ⏳ 等待页面加载...")
            import time
            time.sleep(3)
            
            # 转换 Cookie 格式
            pinchtab_cookies = []
            for cookie in cookies:
                pc = {
                    "name": cookie["name"],
                    "value": cookie["value"],
                    "domain": cookie.get("domain", ".douyin.com"),
                    "path": cookie.get("path", "/"),
                    "secure": cookie.get("secure", False),
                    "httpOnly": cookie.get("httpOnly", False)
                }
                
                if "sameSite" in cookie:
                    pc["sameSite"] = cookie["sameSite"]
                
                if "expiry" in cookie:
                    pc["expires"] = cookie["expiry"]
                
                pinchtab_cookies.append(pc)
            
            # 批量注入 Cookie
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/cookies",
                json={
                    "url": "https://www.douyin.com",
                    "cookies": pinchtab_cookies
                },
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"   ✅ 成功加载 {len(pinchtab_cookies)} 个 Cookie")
                
                # 刷新页面验证
                print("   🔄 刷新页面验证登录状态...")
                response = self.pinchtab_session.post(
                    f"{self.pinchtab_base_url}/tabs/{self.tab_id}/navigate",
                    json={"url": "https://www.douyin.com/"},
                    timeout=15
                )
                time.sleep(3)
                
                print("   ✅ 登录状态已加载")
                return True
            else:
                print(f"   ⚠️  Cookie 加载失败: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"   ❌ 加载登录状态失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def browse_videos(self, duration_seconds=60):
        """刷短视频"""
        print(f"\n📱 开始刷短视频（{duration_seconds}秒）...")
        
        # 创建对话记录
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.conversation_file = Path(f"data/conversations/browse_{timestamp}.json")
        self.conversation_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 检查当前页面
        print("   🔍 检查当前页面...")
        try:
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/text",
                timeout=5
            )
            if response.status_code == 200:
                current_url = response.json().get("url", "")
                print(f"   📍 当前页面: {current_url}")
                
                # 如果不在抖音，才导航
                if "douyin.com" not in current_url:
                    print("   🌐 导航到抖音首页...")
                    response = self.pinchtab_session.post(
                        f"{self.pinchtab_base_url}/tabs/{self.tab_id}/navigate",
                        json={"url": "https://www.douyin.com/"},
                        timeout=10
                    )
                    print("   ⏳ 等待页面加载...")
                    time.sleep(5)
                else:
                    print("   ✅ 已在抖音页面，直接开始")
        except Exception as e:
            print(f"   ⚠️  页面检查失败: {e}")
            print("   💡 尝试继续执行...")
        
        start_time = time.time()
        video_count = 0
        
        while time.time() - start_time < duration_seconds:
            video_count += 1
            self.stats["videos_watched"] += 1
            print(f"\n   📹 视频 #{video_count}")
            
            # 获取当前页面状态
            page_state = self._get_page_state()
            
            # 检查是否进入直播间
            if self._is_live_room(page_state):
                print("   🎥 检测到直播间！")
                self.stats["live_rooms_entered"] += 1
                
                # 检查主播是否欢迎我们
                welcome_detected = self._detect_welcome(page_state)
                
                if welcome_detected:
                    print("   👋 主播欢迎我们！准备回复...")
                    self.stats["welcomes_detected"] += 1
                    self._reply_to_host(page_state)
                    
                    # 停留一会儿
                    time.sleep(5)
                
                # 退出直播间
                print("   ⬅️  退出直播间")
                self._go_back()
            
            # 观看视频（3-5秒，随机）
            import random
            watch_time = random.randint(3, 5)
            print(f"   ⏱️  观看 {watch_time} 秒...")
            time.sleep(watch_time)
            
            # 滑动到下一个视频
            print("   👆 滑动到下一个视频")
            self._swipe_up()
            time.sleep(1)
        
        print(f"\n✅ 刷视频完成！共观看 {video_count} 个视频")
        
        # 打印统计数据
        print("\n📊 统计数据：")
        print(f"   观看视频: {self.stats['videos_watched']}")
        print(f"   进入直播间: {self.stats['live_rooms_entered']}")
        print(f"   检测到欢迎: {self.stats['welcomes_detected']}")
        print(f"   发送消息: {self.stats['messages_sent']}")
        if self.stats['errors'] > 0:
            print(f"   错误次数: {self.stats['errors']}")
        
        self._save_conversation()
    
    def _get_page_state(self):
        """获取当前页面状态"""
        state = {
            "url": "",
            "title": "",
            "text": "",
            "elements": []
        }
        
        try:
            # 获取页面文本（添加超时）
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/text",
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                state["url"] = data.get("url", "")
                state["title"] = data.get("title", "")
                state["text"] = data.get("text", "")
        except requests.exceptions.Timeout:
            print(f"      ⚠️  获取页面状态超时")
            self.stats["errors"] += 1
        except Exception as e:
            print(f"      ⚠️  获取页面状态失败: {e}")
            self.stats["errors"] += 1
        
        return state
    
    def _is_live_room(self, page_state):
        """判断是否进入直播间"""
        url = page_state.get("url", "")
        text = page_state.get("text", "")
        
        # 检查 URL 是否包含 live
        if "live" in url.lower():
            return True
        
        # 检查页面文本是否包含直播间特征
        live_keywords = ["直播中", "在线观众", "送礼物", "点赞", "评论"]
        for keyword in live_keywords:
            if keyword in text:
                return True
        
        return False
    
    def _detect_welcome(self, page_state):
        """检测主播是否欢迎我们"""
        text = page_state.get("text", "")
        
        # 快速关键词检测（节省 API 调用）
        quick_keywords = ["欢迎", "感谢", "来了", "新朋友", "支持", "关注"]
        has_keyword = any(keyword in text for keyword in quick_keywords)
        
        if not has_keyword:
            print("      ℹ️  未检测到欢迎关键词")
            return False
        
        print("      🔍 检测到可能的欢迎语，使用 AI 深度分析...")
        
        # 使用 DeepSeek 分析页面内容
        system_prompt = """你是一个直播间内容分析专家。
        
你的任务：分析直播间的文字内容，判断主播是否在欢迎观众。

欢迎语特征：
- "欢迎xxx来到直播间"
- "感谢xxx的关注"
- "xxx来了"
- "欢迎新朋友"
- "感谢支持"
- "谢谢大家"

返回 JSON 格式：
{
    "is_welcome": true/false,
    "reason": "判断理由",
    "welcome_text": "具体的欢迎语（如果有）"
}"""
        
        user_message = f"""直播间文字内容：

{text[:1000]}

请判断主播是否在欢迎观众。"""
        
        try:
            response = self.deepseek.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content
            
            # 提取 JSON
            import re
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                
                if result.get("is_welcome"):
                    print(f"      💬 欢迎语: {result.get('welcome_text', 'N/A')}")
                    return True
            
        except Exception as e:
            print(f"      ⚠️  AI 分析失败: {e}")
        
        return False
    
    def _reply_to_host(self, page_state):
        """回复主播"""
        print("   💬 准备发送回复...")
        
        # 使用 DeepSeek 生成回复内容
        system_prompt = """你是一个友好的直播间观众。

你的任务：生成一条简短、自然的回复消息。

要求：
- 5-15个字
- 自然、友好
- 不要太正式
- 可以用表情符号

返回 JSON 格式：
{
    "message": "回复内容"
}"""
        
        user_message = "主播欢迎了我，请生成一条回复消息。"
        
        try:
            response = self.deepseek.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.8,
                max_tokens=100
            )
            
            result_text = response.choices[0].message.content
            
            # 提取 JSON
            import re
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                message = result.get("message", "谢谢主播！")
                
                print(f"      📝 回复内容: {message}")
                
                # 发送消息
                self._send_message(message)
                
        except Exception as e:
            print(f"      ⚠️  生成回复失败: {e}")
    
    def _send_message(self, message):
        """发送消息到直播间"""
        # 获取页面元素
        try:
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/snapshot"
            )
            snapshot = response.json()
            nodes = snapshot.get("nodes", [])
            
            # 查找输入框
            input_ref = None
            for node in nodes:
                role = node.get("role", "").lower()
                name = node.get("name", "").lower()
                
                if role in ["textbox", "searchbox"] or "输入" in name or "评论" in name:
                    input_ref = node.get("ref")
                    print(f"      🎯 找到输入框: {input_ref}")
                    break
            
            if not input_ref:
                print("      ⚠️  未找到输入框")
                return
            
            # 点击输入框
            self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                json={
                    "kind": "click",
                    "ref": input_ref
                }
            )
            time.sleep(0.5)
            
            # 输入消息
            self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                json={
                    "kind": "type",
                    "ref": input_ref,
                    "text": message
                }
            )
            time.sleep(0.5)
            
            # 按回车发送
            self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                json={
                    "kind": "press",
                    "key": "Enter"
                }
            )
            
            print("      ✅ 消息已发送")
            self.stats["messages_sent"] += 1
            
        except Exception as e:
            print(f"      ❌ 发送消息失败: {e}")
            self.stats["errors"] += 1
    
    def _swipe_up(self):
        """向上滑动（下一个视频）"""
        try:
            # 使用 JavaScript 模拟滑动
            self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                json={
                    "kind": "evaluate",
                    "script": "window.scrollBy(0, window.innerHeight)"
                }
            )
        except Exception as e:
            print(f"      ⚠️  滑动失败: {e}")
    
    def _go_back(self):
        """返回上一页"""
        try:
            self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                json={
                    "kind": "evaluate",
                    "script": "window.history.back()"
                }
            )
        except Exception as e:
            print(f"      ⚠️  返回失败: {e}")
    
    def _save_conversation(self):
        """保存对话历史和统计数据"""
        if self.conversation_file:
            data = {
                "conversation": self.conversation_history,
                "stats": self.stats,
                "timestamp": datetime.now().isoformat()
            }
            
            with open(self.conversation_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"\n💾 对话历史已保存: {self.conversation_file}")


def main():
    """主函数"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv(override=True)
    
    print("="*70)
    print("抖音直播间互动工具")
    print("="*70)
    
    # 获取 API Key
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        print("❌ 未设置 DEEPSEEK_API_KEY")
        return
    
    # 创建客户端
    client = LiveInteraction(api_key)
    
    # 连接到 PinchTab（创建新实例）
    if not client.connect_to_pinchtab():
        print("❌ 连接失败")
        return
    
    # 加载登录状态
    print("\n💡 提示：需要登录状态才能刷视频")
    print("   选项 1: 从保存的会话加载（推荐）")
    print("   选项 2: 手动在浏览器中登录")
    
    choice = input("\n   使用选项 1 加载登录状态？(y/n): ").strip().lower()
    
    if choice == 'y':
        if not client.copy_login_from_saved_session():
            print("\n⚠️  登录状态加载失败")
            print("   你可以手动在浏览器中登录，然后按回车继续")
            input("   登录完成后按回车...")
    else:
        print("\n   请在浏览器中手动登录抖音")
        input("   登录完成后按回车...")
    
    try:
        # 开始刷视频
        client.browse_videos(duration_seconds=120)  # 刷2分钟
        
    except KeyboardInterrupt:
        print("\n\n👋 用户退出")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
