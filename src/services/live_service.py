"""
直播间互动服务 - AI 驱动版本
DeepSeek 作为大脑分析页面并决策，PinchTab 作为手脚执行操作
"""

import time
import json
import base64
from pathlib import Path
from datetime import datetime
from typing import Optional
from openai import OpenAI

from ..core import PinchTabClient, DouyinClient


class LiveService:
    """直播间互动服务 - AI 驱动"""
    
    def __init__(self, pinchtab_url: str = "http://localhost:9867", deepseek_api_key: str = None):
        self.pinchtab = PinchTabClient(pinchtab_url)
        self.douyin = DouyinClient(self.pinchtab)
        
        # DeepSeek 客户端（AI 大脑）
        if not deepseek_api_key:
            import os
            deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")
        
        if deepseek_api_key:
            self.deepseek = OpenAI(
                api_key=deepseek_api_key,
                base_url="https://api.deepseek.com"
            )
        else:
            print("⚠️  未配置 DEEPSEEK_API_KEY，将使用硬编码模式")
            self.deepseek = None
        
        # 对话历史
        self.conversation_history = []
        self.conversation_file = None
    
    def connect(self, profile_name: str = "douyin_cyberstroll跨境电商", headless: bool = False) -> bool:
        """连接到浏览器实例"""
        return self.pinchtab.connect(profile_name, headless)
    
    def enter_and_chat(self, keyword: str, message: str = "hello 我是ai") -> bool:
        """进入直播间并发送消息 - AI 驱动版本"""
        
        try:
            if self.deepseek:
                return self._ai_driven_chat(keyword, message)
            else:
                return self._hardcoded_chat(keyword, message)
        finally:
            # 任务完成后清理实例
            self.pinchtab.cleanup()
    
    def _ai_driven_chat(self, keyword: str, message: str) -> bool:
        """AI 驱动的直播间互动"""
        print("\n" + "="*70)
        print("抖音直播间互动 - AI 驱动")
        print("="*70)
        
        # 创建对话记录
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.conversation_file = Path(f"data/conversations/live_{timestamp}.json")
        self.conversation_file.parent.mkdir(parents=True, exist_ok=True)
        self.conversation_history = []
        
        # 系统提示词 - 超简洁版
        system_prompt = f"""你是浏览器自动化专家。任务：进入主播 '{keyword}' 的直播间并发送消息 '{message}'

当前：搜索结果页 https://www.douyin.com/search/{keyword}?type=live

操作：find_live_room, navigate, smart_click, type, press, wait, screenshot, done

返回 JSON：{{"thought": "思考", "action": "操作", "params": {{}}, "next": "下一步"}}

流程（2步）：

1. 查找并进入直播间
   - 执行：{{"action": "find_live_room", "params": {{}}}}
   - 系统会自动找到 URL 并导航到直播间
   - 然后等待 5 秒：{{"action": "wait", "params": {{"seconds": 5}}}}

2. 发送消息
   - 查找输入框（role=textbox，名称可能包含"聊天"、"说点什么"等）
   - 点击输入框：{{"action": "smart_click", "params": {{"ref": "输入框ref"}}}}
   - 输入消息：{{"action": "type", "params": {{"ref": "输入框ref", "text": "{message}"}}}}
   - 按 Enter：{{"action": "press", "params": {{"key": "Enter"}}}}
   - 等待 2 秒：{{"action": "wait", "params": {{"seconds": 2}}}}
   - 截图：{{"action": "screenshot", "params": {{}}}}
   - 完成：{{"action": "done", "params": {{}}}}

注意：
- 如果找不到输入框，可能未登录，等待 5 秒后截图并 done
- 不要重复相同操作超过 2 次
- 最多 10 轮完成任务"""
        
        self._add_message("system", system_prompt)
        
        # 直接导航到搜索结果页面（带关键词和直播类型）
        print(f"\n🌐 导航到抖音直播搜索页面...")
        search_url = f"https://www.douyin.com/search/{keyword}?type=live"
        self.pinchtab.navigate(search_url, wait_seconds=3)
        
        # AI 驱动的互动流程
        print(f"\n🧠 启动 AI 驱动模式...")
        max_iterations = 15
        
        for iteration in range(max_iterations):
            print(f"\n{'='*70}")
            print(f"第 {iteration + 1} 轮 - DeepSeek 分析中...")
            print(f"{'='*70}")
            
            # 1. 获取当前页面状态
            page_state = self._get_page_state()
            
            # 2. 发送给 DeepSeek 分析
            user_message = f"""当前页面状态：

URL: {page_state['url']}
标题: {page_state['title']}

可交互元素（前20个）：
{json.dumps(page_state['elements'][:20], indent=2, ensure_ascii=False)}

页面文本片段：
{page_state['text'][:500]}

请分析页面，决定下一步操作。"""
            
            self._add_message("user", user_message)
            
            # 调用 DeepSeek
            response = self._call_deepseek()
            self._add_message("assistant", response)
            
            # 3. 解析并执行指令
            try:
                instruction = json.loads(response)
                print(f"💭 思考: {instruction.get('thought', 'N/A')}")
                print(f"🎯 操作: {instruction.get('action', 'N/A')}")
                
                action = instruction.get("action")
                params = instruction.get("params", {})
                
                if action == "done":
                    print("✅ AI 判断任务完成！")
                    self._save_screenshot("live_final")
                    self._save_conversation()
                    return True
                
                # 执行操作
                self._execute_action(action, params)
                
                # 保存对话历史
                self._save_conversation()
                
                # 等待页面响应
                time.sleep(2)
                
            except json.JSONDecodeError as e:
                print(f"⚠️  AI 返回格式错误: {e}")
                print(f"原始响应: {response[:200]}")
                continue
            except Exception as e:
                print(f"❌ 执行失败: {e}")
                continue
        
        print(f"\n⚠️  达到最大迭代次数，任务可能未完成")
        self._save_conversation()
        return False
    
    def _hardcoded_chat(self, keyword: str, message: str) -> bool:
        """硬编码的直播间互动（备用）"""
        print("\n" + "="*70)
        print("抖音直播间互动 - 硬编码模式")
        print("="*70)
        
        # 步骤 1: 导航到抖音首页
        print(f"\n📍 步骤 1: 导航到抖音首页...")
        if not self.pinchtab.navigate("https://www.douyin.com/", wait_seconds=5):
            print("   ❌ 导航失败")
            return False
        print("   ✅ 已到达抖音首页")
        
        # 步骤 2: 搜索直播间
        print(f"\n📍 步骤 2: 搜索主播 '{keyword}'...")
        if not self.douyin.search_live_room(keyword):
            return False
        
        # 步骤 3: 查找直播间链接
        print(f"\n📍 步骤 3: 查找直播间链接...")
        element_info = self.douyin.find_live_room_link(keyword)
        if not element_info:
            return False
        
        # 步骤 4: 进入直播间
        print(f"\n📍 步骤 4: 进入直播间...")
        if not self.douyin.enter_live_room(element_info["ref"], element_info):
            return False
        
        # 截图
        self._save_screenshot("live")
        
        # 步骤 5: 发送消息
        print(f"\n📍 步骤 5: 发送消息...")
        if not self.douyin.send_message(message):
            return False
        
        time.sleep(2)
        
        # 截图
        self._save_screenshot("sent")
        
        print(f"\n✅ 完成！成功进入直播间并发送消息")
        return True
    
    def _get_page_state(self) -> dict:
        """获取当前页面状态"""
        state = {
            "url": "",
            "title": "",
            "elements": [],
            "text": ""
        }
        
        try:
            # 获取页面文本
            response = self.pinchtab.get_page_text()
            state["url"] = response.get("url", "")
            state["title"] = response.get("title", "")
            state["text"] = response.get("text", "")
        except Exception as e:
            print(f"   ⚠️  获取页面文本失败: {e}")
        
        try:
            # 获取可交互元素
            snapshot = self.pinchtab.get_snapshot()
            nodes = snapshot.get("nodes", [])
            
            # 过滤可交互元素
            interactive_elements = []
            for node in nodes:
                role = node.get("role", "")
                name = node.get("name", "")
                ref = node.get("ref", "")
                
                interactive_roles = [
                    "button", "link", "textbox", "searchbox",
                    "combobox", "checkbox", "radio", "tab"
                ]
                
                if role.lower() in interactive_roles or node.get("focusable"):
                    interactive_elements.append({
                        "ref": ref,
                        "role": role,
                        "name": name,
                        "value": node.get("value", "")
                    })
            
            state["elements"] = interactive_elements
            
        except Exception as e:
            print(f"   ⚠️  获取元素失败: {e}")
        
        return state
    
    def _call_deepseek(self) -> str:
        """调用 DeepSeek API"""
        try:
            response = self.deepseek.chat.completions.create(
                model="deepseek-chat",
                messages=self.conversation_history,
                temperature=0.7,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"   ❌ DeepSeek 调用失败: {e}")
            return '{"action": "wait", "params": {"seconds": 2}, "thought": "API 调用失败"}'
    
    def _execute_action(self, action: str, params: dict):
        """执行操作"""
        print(f"   🤖 执行: {action}")
        
        try:
            if action == "navigate":
                url = params.get("url")
                self.pinchtab.navigate(url, wait_seconds=3)
                print(f"   ✅ 已导航到: {url}")
            
            elif action == "get_href":
                ref = params.get("ref")
                element_name = params.get("element_name", "")
                
                # 首先从 snapshot 中找到元素的 nodeId
                snapshot = self.pinchtab.get_snapshot()
                nodes = snapshot.get("nodes", [])
                target_node = None
                for node in nodes:
                    if node.get("ref") == ref:
                        target_node = node
                        break
                
                if not target_node:
                    print(f"   ❌ 未找到元素 {ref}")
                    return
                
                node_id = target_node.get("nodeId")
                element_name = target_node.get("name", "")
                
                # 使用 nodeId 通过 CDP 获取 href
                # 由于 PinchTab 可能不支持直接通过 nodeId 获取属性，
                # 我们使用文本内容来定位元素
                js_script = f"""
                (function() {{
                    const links = Array.from(document.querySelectorAll('a'));
                    const target = links.find(el => {{
                        const text = el.textContent.trim();
                        return text.includes('{element_name}') || text === '{element_name}';
                    }});
                    return target ? target.href : null;
                }})();
                """
                
                response = self.pinchtab.session.post(
                    f"{self.pinchtab.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
                    json={"expression": js_script},
                    timeout=5
                )
                
                if response.status_code == 200:
                    href = response.json().get("result")
                    if href and href.startswith("http"):
                        print(f"   ✅ 获取到 URL: {href}")
                        # 添加到对话历史，让 AI 知道 URL
                        self._add_message("system", f"获取到直播间 URL: {href}，建议下一步使用 navigate 操作跳转到这个 URL")
                    else:
                        print(f"   ❌ 未获取到有效 URL (result: {href})")
                else:
                    print(f"   ❌ 获取失败: HTTP {response.status_code}")
            
            elif action == "find_live_room":
                # 在页面中查找直播间 URL
                js_script = """
                (function() {
                    // 方法1: 查找所有包含 live.douyin.com 的链接
                    const links = Array.from(document.querySelectorAll('a'));
                    for (const link of links) {
                        if (link.href && link.href.includes('live.douyin.com/') && /\\/\\d+/.test(link.href)) {
                            return link.href.split('?')[0]; // 移除查询参数
                        }
                    }
                    
                    // 方法2: 查找页面中所有包含 live.douyin.com 的文本
                    const bodyText = document.body.innerHTML;
                    const liveUrlMatch = bodyText.match(/https?:\\/\\/live\\.douyin\\.com\\/\\d+/);
                    if (liveUrlMatch) {
                        return liveUrlMatch[0];
                    }
                    
                    // 方法3: 查找 data 属性中可能包含的直播间信息
                    const allElements = Array.from(document.querySelectorAll('[data-e2e], [data-room-id], [data-live-id]'));
                    for (const el of allElements) {
                        const dataAttrs = Array.from(el.attributes).map(attr => attr.value).join(' ');
                        const match = dataAttrs.match(/live\\.douyin\\.com\\/\\d+|room[_-]?id[\"']?:\\s*[\"']?(\\d+)/i);
                        if (match) {
                            if (match[0].includes('live.douyin.com')) {
                                return 'https://' + match[0];
                            } else if (match[1]) {
                                return 'https://live.douyin.com/' + match[1];
                            }
                        }
                    }
                    
                    return null;
                })();
                """
                
                response = self.pinchtab.session.post(
                    f"{self.pinchtab.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
                    json={"expression": js_script},
                    timeout=10
                )
                
                if response.status_code == 200:
                    live_url = response.json().get("result")
                    if live_url and live_url.startswith("http"):
                        print(f"   ✅ 找到直播间 URL: {live_url}")
                        # 找到 URL 后立即导航，不要等 AI 下一轮决策
                        print(f"   🚀 立即导航到直播间...")
                        self.pinchtab.navigate(live_url, wait_seconds=10)  # 等待更长时间
                        print(f"   ✅ 已进入直播间，等待加载...")
                        
                        # 立即查找聊天输入框
                        print(f"   🔍 查找聊天输入框...")
                        time.sleep(3)  # 额外等待
                        self._execute_action("find_chat_input", {})
                    else:
                        print(f"   ❌ 未找到直播间 URL，可能主播不在线或页面结构有变化")
                else:
                    print(f"   ❌ 查找失败: HTTP {response.status_code}")
            
            elif action == "find_chat_input":
                # 在直播间页面查找聊天输入框
                js_script = """
                (function() {
                    // 查找所有可能的输入框
                    const inputs = Array.from(document.querySelectorAll('input, textarea, [contenteditable="true"]'));
                    const results = [];
                    
                    for (const input of inputs) {
                        const placeholder = input.placeholder || input.getAttribute('placeholder') || '';
                        const ariaLabel = input.getAttribute('aria-label') || '';
                        const className = input.className || '';
                        const id = input.id || '';
                        
                        // 检查是否是聊天输入框
                        const text = (placeholder + ariaLabel + className + id).toLowerCase();
                        if (text.includes('聊天') || text.includes('说点') || text.includes('发送') || 
                            text.includes('chat') || text.includes('message') || text.includes('comment')) {
                            results.push({
                                tag: input.tagName,
                                type: input.type || 'text',
                                placeholder: placeholder,
                                ariaLabel: ariaLabel,
                                className: className.substring(0, 50),
                                id: id,
                                visible: input.offsetParent !== null
                            });
                        }
                    }
                    
                    return {
                        found: results.length > 0,
                        count: results.length,
                        inputs: results
                    };
                })();
                """
                
                response = self.pinchtab.session.post(
                    f"{self.pinchtab.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
                    json={"expression": js_script},
                    timeout=10
                )
                
                if response.status_code == 200:
                    result = response.json().get("result", {})
                    if result.get("found"):
                        print(f"   ✅ 找到 {result['count']} 个可能的输入框：")
                        for i, inp in enumerate(result.get("inputs", [])[:3]):
                            print(f"      {i+1}. {inp['tag']} - placeholder: '{inp['placeholder']}' - visible: {inp['visible']}")
                    else:
                        print(f"   ❌ 未找到聊天输入框，可能需要登录或页面未完全加载")
                else:
                    print(f"   ❌ 查找失败: HTTP {response.status_code}")
            
            elif action == "smart_click":
                ref = params.get("ref")
                element_info = params.get("element_info", {})
                result = self.pinchtab.smart_click(ref, element_info)
                if result["success"]:
                    print(f"   ✅ 智能点击成功（方法: {result['method']}）")
                else:
                    print(f"   ❌ 智能点击失败")
            
            elif action == "type":
                ref = params.get("ref")
                text = params.get("text")
                self.pinchtab.click(ref)
                time.sleep(0.5)
                self.pinchtab.type_text(ref, text)
                print(f"   ✅ 已输入: {text}")
            
            elif action == "press":
                key = params.get("key", "Enter")
                self.pinchtab.press_key(key)
                print(f"   ✅ 已按键: {key}")
            
            elif action == "wait":
                seconds = params.get("seconds", 2)
                print(f"   ⏳ 等待 {seconds} 秒...")
                time.sleep(seconds)
            
            elif action == "screenshot":
                self._save_screenshot("ai_step")
            
            else:
                print(f"   ⚠️  未知操作: {action}")
        
        except Exception as e:
            print(f"   ❌ 操作失败: {e}")
    
    def _add_message(self, role: str, content: str):
        """添加消息到对话历史"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def _save_conversation(self):
        """保存对话历史"""
        if self.conversation_file:
            with open(self.conversation_file, 'w', encoding='utf-8') as f:
                json.dump(self.conversation_history, f, indent=2, ensure_ascii=False)
    
    def _save_screenshot(self, prefix: str) -> Optional[Path]:
        """保存截图"""
        print("   📸 截图保存...")
        
        screenshot_base64 = self.pinchtab.screenshot()
        if not screenshot_base64:
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        screenshot_file = Path(f"data/screenshots/{prefix}_{timestamp}.png")
        screenshot_file.parent.mkdir(parents=True, exist_ok=True)
        
        image_data = base64.b64decode(screenshot_base64)
        with open(screenshot_file, 'wb') as f:
            f.write(image_data)
        
        print(f"   ✅ 截图: {screenshot_file}")
        return screenshot_file
