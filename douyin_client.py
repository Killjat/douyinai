"""
抖音客户端 - Selenium 登录 + PinchTab 执行任务
"""

import time
import json
import requests
from pathlib import Path
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from openai import OpenAI


class DouyinClient:
    """抖音自动化客户端"""
    
    def __init__(self, deepseek_api_key):
        self.driver = None
        self.cookies = []
        self.pinchtab_base_url = "http://localhost:9867"
        self.pinchtab_session = requests.Session()
        self.instance_id = None
        self.tab_id = None
        self.cookies_file = Path("data/sessions/douyin_cookies.json")
        self.profile_dir = Path.home() / ".douyin_profile"  # 共享 Profile
        
        # DeepSeek 客户端（大脑）
        self.deepseek = OpenAI(
            api_key=deepseek_api_key,
            base_url="https://api.deepseek.com"
        )
        
        # 对话历史（保存整个沟通过程）
        self.conversation_history = []
        self.conversation_file = None
    
    def start(self):
        """启动 Selenium 浏览器（使用共享 Profile）"""
        print("\n🚀 启动浏览器...")
        
        # 配置 Chrome 选项 - 使用共享 Profile
        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument(f"--user-data-dir={self.profile_dir}")
        
        # 创建 WebDriver
        self.driver = webdriver.Chrome(options=chrome_options)
        print("   ✅ 浏览器已启动（共享 Profile）")
    
    def login(self):
        """打开抖音创作者平台，自动检测登录状态"""
        print("\n🔐 打开抖音创作者平台...")
        
        # 导航到抖音创作者平台
        url = "https://creator.douyin.com/"
        self.driver.get(url)
        print(f"   ✅ 已打开: {url}")
        
        # 等待页面加载
        time.sleep(3)
        
        print("\n⏳ 请在浏览器中完成登录（扫码或账号密码）...")
        print("   系统会自动检测登录状态...")
        
        # 自动检测登录状态（每3秒检查一次）
        max_wait = 300  # 最多等待5分钟
        elapsed = 0
        
        while elapsed < max_wait:
            time.sleep(3)
            elapsed += 3
            
            # 检查当前 URL 和页面内容
            current_url = self.driver.current_url
            
            # 如果 URL 不再包含 login，说明已登录
            if "login" not in current_url.lower():
                print(f"   ✅ 检测到登录成功！当前页面: {current_url}")
                
                # 保存 Cookie
                self.save_cookies()
                return True
            
            # 每30秒提示一次
            if elapsed % 30 == 0:
                print(f"   ⏳ 等待登录中... ({elapsed}s)")
        
        print("   ❌ 登录超时")
        return False
    
    def save_cookies(self):
        """保存 Selenium 的 Cookie 和完整浏览器指纹"""
        print("\n💾 保存登录状态和浏览器指纹...")
        self.cookies = self.driver.get_cookies()
        
        # 获取完整浏览器指纹
        fingerprint_script = """
        return {
            userAgent: navigator.userAgent,
            language: navigator.language,
            languages: navigator.languages,
            platform: navigator.platform,
            hardwareConcurrency: navigator.hardwareConcurrency,
            deviceMemory: navigator.deviceMemory,
            maxTouchPoints: navigator.maxTouchPoints,
            screenWidth: screen.width,
            screenHeight: screen.height,
            screenColorDepth: screen.colorDepth,
            screenPixelDepth: screen.pixelDepth,
            windowWidth: window.innerWidth,
            windowHeight: window.innerHeight,
            timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
            timezoneOffset: new Date().getTimezoneOffset(),
            doNotTrack: navigator.doNotTrack,
            cookieEnabled: navigator.cookieEnabled,
            webdriver: navigator.webdriver
        };
        """
        
        fingerprint = self.driver.execute_script(fingerprint_script)
        
        # 保存到文件
        session_data = {
            "cookies": self.cookies,
            "fingerprint": fingerprint
        }
        
        self.cookies_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.cookies_file, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)
        
        print(f"   ✅ 已保存 {len(self.cookies)} 个 Cookie")
        print(f"   ✅ 已保存完整浏览器指纹")
        print(f"      - User-Agent: {fingerprint['userAgent'][:50]}...")
        print(f"      - 语言: {fingerprint['language']}")
        print(f"      - 时区: {fingerprint['timezone']}")
        print(f"      - 屏幕: {fingerprint['screenWidth']}x{fingerprint['screenHeight']}")
        print(f"      - CPU 核心: {fingerprint['hardwareConcurrency']}")
    
    def close(self):
        """关闭浏览器"""
        if self.driver:
            try:
                self.driver.quit()
                print("\n✅ 浏览器已关闭")
            except:
                pass

    
    def switch_to_pinchtab(self):
        """切换到 PinchTab 并加载 Cookie 和浏览器特征"""
        print("\n🔄 切换到 PinchTab...")
        
        # 加载保存的会话数据
        with open(self.cookies_file, 'r', encoding='utf-8') as f:
            session_data = json.load(f)
        
        self.cookies = session_data["cookies"]
        fingerprint = session_data["fingerprint"]
        
        # 关闭 Selenium
        if self.driver:
            self.driver.quit()
            print("   ✅ Selenium 浏览器已关闭")
        
        # 启动 PinchTab 服务
        print("   🚀 启动 PinchTab 服务...")
        try:
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/health", 
                timeout=2
            )
            print("   ✅ PinchTab 服务已运行")
        except:
            print("   ⚠️  PinchTab 服务未运行，正在启动...")
            import subprocess
            subprocess.Popen(
                ["pinchtab", "server"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            time.sleep(5)
            print("   ✅ PinchTab 服务已启动")
        
        # 创建浏览器实例（使用相同的 User-Agent）
        print(f"   🎭 使用相同浏览器特征: {fingerprint['userAgent'][:50]}...")
        
        # 创建新实例（每次都创建新的，避免状态问题）
        try:
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/instances/launch",
                json={
                    "name": "douyin_uploader",
                    "headless": False,
                    "userAgent": fingerprint["userAgent"]
                }
            )
            
            # 检查响应
            if response.status_code == 200 or response.status_code == 201:
                data = response.json()
                if "id" in data:
                    self.instance_id = data["id"]
                    print(f"   ✅ PinchTab 实例已创建: {self.instance_id}")
                else:
                    print(f"   ⚠️  响应格式异常: {data}")
                    raise Exception("Invalid response format")
            else:
                # 可能是实例已存在
                error_text = response.text
                if "already has an active instance" in error_text:
                    print(f"   ⚠️  实例已存在，尝试获取...")
                    # 获取现有实例
                    response = self.pinchtab_session.get(
                        f"{self.pinchtab_base_url}/instances"
                    )
                    instances = response.json()
                    for inst in instances:
                        if inst.get("profileName") == "douyin_uploader":
                            self.instance_id = inst['id']
                            print(f"   ✅ 使用已存在实例: {self.instance_id}")
                            break
                else:
                    print(f"   ❌ 创建实例失败: {response.status_code} - {error_text}")
                    raise Exception(f"Failed to create instance: {error_text}")
        except Exception as e:
            print(f"   ❌ 实例管理失败: {e}")
            raise
        
        time.sleep(5)  # 等待实例完全启动
        
        # 获取标签页
        response = self.pinchtab_session.get(
            f"{self.pinchtab_base_url}/instances/{self.instance_id}/tabs"
        )
        response.raise_for_status()
        tabs = response.json()
        
        if tabs:
            self.tab_id = tabs[0]["id"]
        else:
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/instances/{self.instance_id}/tabs/open",
                json={"url": "about:blank"}
            )
            response.raise_for_status()
            self.tab_id = response.json()["id"]
        
        print(f"   ✅ 标签页已就绪: {self.tab_id}")
        
        # 设置窗口大小（与 Selenium 一致）
        try:
            self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                json={
                    "kind": "evaluate",
                    "script": f"window.resizeTo({fingerprint['windowWidth']}, {fingerprint['windowHeight']})"
                }
            )
            print(f"   ✅ 窗口大小已设置: {fingerprint['windowWidth']}x{fingerprint['windowHeight']}")
        except:
            pass
        
        # 注入浏览器指纹（覆盖 navigator 属性）
        print("   🎭 注入完整浏览器指纹...")
        fingerprint_injection = f"""
        // 覆盖 navigator 属性
        Object.defineProperty(navigator, 'hardwareConcurrency', {{
            get: () => {fingerprint.get('hardwareConcurrency', 8)}
        }});
        
        Object.defineProperty(navigator, 'deviceMemory', {{
            get: () => {fingerprint.get('deviceMemory', 8)}
        }});
        
        Object.defineProperty(navigator, 'maxTouchPoints', {{
            get: () => {fingerprint.get('maxTouchPoints', 0)}
        }});
        
        Object.defineProperty(navigator, 'language', {{
            get: () => '{fingerprint.get('language', 'zh-CN')}'
        }});
        
        Object.defineProperty(navigator, 'languages', {{
            get: () => {json.dumps(fingerprint.get('languages', ['zh-CN', 'zh', 'en']))}
        }});
        
        Object.defineProperty(navigator, 'platform', {{
            get: () => '{fingerprint.get('platform', 'MacIntel')}'
        }});
        
        Object.defineProperty(navigator, 'webdriver', {{
            get: () => undefined
        }});
        
        // 覆盖 screen 属性
        Object.defineProperty(screen, 'width', {{
            get: () => {fingerprint.get('screenWidth', 1920)}
        }});
        
        Object.defineProperty(screen, 'height', {{
            get: () => {fingerprint.get('screenHeight', 1080)}
        }});
        
        Object.defineProperty(screen, 'colorDepth', {{
            get: () => {fingerprint.get('screenColorDepth', 24)}
        }});
        
        console.log('✅ 浏览器指纹已注入');
        """
        
        try:
            self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                json={
                    "kind": "evaluate",
                    "script": fingerprint_injection
                }
            )
            print("   ✅ 浏览器指纹已注入")
        except Exception as e:
            print(f"   ⚠️  指纹注入失败: {e}")
        
        # 导航到抖音
        print("   🌐 导航到抖音创作者平台...")
        response = self.pinchtab_session.post(
            f"{self.pinchtab_base_url}/tabs/{self.tab_id}/navigate",
            json={"url": "https://creator.douyin.com/"}
        )
        response.raise_for_status()
        time.sleep(2)
        
        # 加载 Cookie（批量注入）
        print("   🍪 加载登录状态...")
        
        # 转换 Cookie 格式（Selenium -> PinchTab）
        pinchtab_cookies = []
        for cookie in self.cookies:
            pc = {
                "name": cookie["name"],
                "value": cookie["value"],
                "domain": cookie.get("domain", ".douyin.com"),
                "path": cookie.get("path", "/"),
                "secure": cookie.get("secure", False),
                "httpOnly": cookie.get("httpOnly", False)
            }
            
            # sameSite 字段转换
            if "sameSite" in cookie:
                pc["sameSite"] = cookie["sameSite"]
            
            # expiry -> expires
            if "expiry" in cookie:
                pc["expires"] = cookie["expiry"]
            
            pinchtab_cookies.append(pc)
        
        # 批量注入 Cookie
        try:
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/cookies",
                json={
                    "url": "https://creator.douyin.com",
                    "cookies": pinchtab_cookies
                }
            )
            response.raise_for_status()
            print(f"   ✅ 成功加载 {len(pinchtab_cookies)} 个 Cookie")
        except Exception as e:
            print(f"   ⚠️  Cookie 加载失败: {e}")
            print(f"   响应: {response.text if 'response' in locals() else 'N/A'}")
        
        # 刷新页面验证登录状态
        print("   🔄 刷新页面验证登录...")
        response = self.pinchtab_session.post(
            f"{self.pinchtab_base_url}/tabs/{self.tab_id}/navigate",
            json={"url": "https://creator.douyin.com/"}
        )
        response.raise_for_status()
        time.sleep(3)
        
        print("   ✅ PinchTab 已就绪，浏览器特征已同步")

    
    def verify_login(self):
        """验证 PinchTab 中的登录状态并截图"""
        print("\n🔍 验证登录状态...")
        
        # 获取当前页面 URL
        try:
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                json={
                    "kind": "evaluate",
                    "script": "window.location.href"
                }
            )
            response.raise_for_status()
            current_url = response.json().get("result", "")
            print(f"   当前页面: {current_url}")
        except Exception as e:
            print(f"   ⚠️  获取 URL 失败: {e}")
        
        # 截图
        print("   📸 正在截图...")
        try:
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/screenshot",
                params={"quality": 80}
            )
            response.raise_for_status()
            
            # 保存截图
            screenshot_file = Path("data/screenshots/pinchtab_login_verify.png")
            screenshot_file.parent.mkdir(parents=True, exist_ok=True)
            
            import base64
            screenshot_data = response.json()
            if "base64" in screenshot_data:
                image_data = base64.b64decode(screenshot_data["base64"])
                with open(screenshot_file, 'wb') as f:
                    f.write(image_data)
                print(f"   ✅ 截图已保存: {screenshot_file}")
            else:
                print("   ⚠️  截图数据格式错误")
        except Exception as e:
            print(f"   ⚠️  截图失败: {e}")
        
        # 检查页面内容
        print("   🔍 检查页面内容...")
        try:
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/text",
                params={"mode": "readable"}
            )
            response.raise_for_status()
            page_text = response.json().get("text", "")
            
            # 检查是否包含登录后的关键词
            if "发布视频" in page_text or "创作" in page_text:
                print("   ✅ 登录状态有效！页面包含创作相关内容")
                return True
            elif "登录" in page_text or "扫码" in page_text:
                print("   ❌ 登录状态失效！页面要求重新登录")
                return False
            else:
                print("   ⚠️  无法确定登录状态")
                print(f"   页面文本片段: {page_text[:200]}...")
                return False
        except Exception as e:
            print(f"   ⚠️  检查页面内容失败: {e}")
            return False

    
    def upload_video(self, video_path):
        """上传视频 - DeepSeek 和 PinchTab 双向沟通"""
        print(f"\n📹 开始上传视频: {video_path}")
        
        # 创建对话记录文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.conversation_file = Path(f"data/conversations/upload_{timestamp}.json")
        self.conversation_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 初始化对话历史
        self.conversation_history = []
        
        # 系统提示词
        system_prompt = """你是一个浏览器自动化专家，负责指挥 PinchTab 完成抖音视频上传任务。

你的工作流程：
1. 分析当前页面的 Accessibility Tree（可交互元素）
2. 决定下一步操作（点击、输入、滚动等）
3. 返回 JSON 格式的操作指令

可用操作：
- navigate: 导航到 URL
- click: 点击元素（使用 ref，如 e5）
- type: 输入文本（使用 ref + text）
- scroll: 滚动页面（direction: up/down, amount: 像素）
- wait: 等待（seconds）
- screenshot: 截图
- upload_file: 上传文件（使用 Selenium，params: {file_path: "路径"}）
- done: 任务完成

返回格式（必须是纯 JSON）：
{
    "thought": "你的思考过程",
    "action": "操作类型",
    "params": {操作参数},
    "next": "下一步计划"
}

重要说明：
- PinchTab 用于页面导航、点击、输入等常规操作
- 文件上传使用 upload_file 操作，系统会自动切换到 Selenium 完成上传，然后切回 PinchTab
- 你不需要关心底层实现，只需要在需要上传文件时使用 upload_file 操作

当前任务：上传视频到抖音创作者平台
视频路径：""" + str(video_path) + """

工作流程建议：
1. 导航到上传页面
2. 找到文件上传按钮或输入框
3. 使用 upload_file 操作上传文件
4. 等待上传完成
5. 填写标题等信息
6. 点击发布按钮"""
        
        self._add_message("system", system_prompt)
        
        # 开始对话循环
        max_iterations = 20
        for iteration in range(max_iterations):
            print(f"\n🔄 第 {iteration + 1} 轮对话...")
            
            # 1. 获取当前页面状态（PinchTab）
            page_state = self._get_page_state()
            
            # 2. 发送给 DeepSeek（大脑思考）
            user_message = f"""当前页面状态：

URL: {page_state['url']}
标题: {page_state['title']}

可交互元素（Accessibility Tree）：
{json.dumps(page_state['elements'], indent=2, ensure_ascii=False)}

页面文本片段：
{page_state['text'][:500]}

请分析页面，决定下一步操作。"""
            
            self._add_message("user", user_message)
            
            # 调用 DeepSeek
            response = self._call_deepseek()
            self._add_message("assistant", response)
            
            # 3. 解析 DeepSeek 的指令
            try:
                instruction = json.loads(response)
                print(f"   💭 思考: {instruction.get('thought', 'N/A')}")
                print(f"   🎯 操作: {instruction.get('action', 'N/A')}")
            except:
                print(f"   ⚠️  DeepSeek 返回格式错误，重试...")
                continue
            
            # 4. 执行操作（PinchTab）
            action = instruction.get("action")
            params = instruction.get("params", {})
            
            if action == "done":
                print("   ✅ 任务完成！")
                break
            
            result = self._execute_action(action, params)
            
            # 5. 保存对话历史
            self._save_conversation()
            
            # 等待页面响应
            time.sleep(2)
        
        print(f"\n💾 对话历史已保存: {self.conversation_file}")
    
    def _get_page_state(self):
        """获取当前页面状态"""
        state = {
            "url": "",
            "title": "",
            "elements": [],
            "text": ""
        }
        
        try:
            # 获取 URL 和标题
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/text"
            )
            if response.status_code == 200:
                data = response.json()
                state["url"] = data.get("url", "")
                state["title"] = data.get("title", "")
                state["text"] = data.get("text", "")
        except Exception as e:
            print(f"      ⚠️  获取页面文本失败: {e}")
        
        try:
            # 获取可交互元素（使用正确的 API）
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/snapshot"
            )
            if response.status_code == 200:
                snapshot = response.json()
                # 提取所有节点
                nodes = snapshot.get("nodes", [])
                
                # 过滤可交互元素
                interactive_elements = []
                for node in nodes:
                    # 检查是否可交互
                    role = node.get("role", "")
                    name = node.get("name", "")
                    ref = node.get("ref", "")
                    
                    # 可交互的角色类型
                    interactive_roles = [
                        "button", "link", "textbox", "searchbox", 
                        "combobox", "checkbox", "radio", "tab",
                        "menuitem", "option", "switch"
                    ]
                    
                    if role.lower() in interactive_roles or node.get("focusable"):
                        interactive_elements.append({
                            "ref": ref,
                            "role": role,
                            "name": name,
                            "value": node.get("value", "")
                        })
                
                state["elements"] = interactive_elements[:30]  # 取前30个
                print(f"      📋 找到 {len(interactive_elements)} 个可交互元素")
        except Exception as e:
            print(f"      ⚠️  获取元素失败: {e}")
        
        return state
    
    def _call_deepseek(self):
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
            return '{"action": "wait", "params": {"seconds": 2}, "thought": "API 调用失败，等待重试"}'
    
    def smart_click(self, ref, element_info=None):
        """
        智能点击：尝试多种点击方式直到成功
        
        这是修复 PinchTab 点击操作失效问题的核心方法。
        按优先级尝试多种点击方式：
        1. JavaScript 直接点击（最可靠）
        2. 滚动到元素后 JavaScript 点击
        3. 获取 href 并直接导航（仅限链接）
        4. PinchTab 原生 click（最后尝试）
        
        Args:
            ref: 元素的 ref 属性（如 "e5"）
            element_info: 元素信息（可选，用于日志和决策）
                {
                    "name": "元素名称",
                    "role": "元素角色（link/button/image等）",
                    "href": "链接地址（如果是链接）"
                }
        
        Returns:
            dict: {
                "success": bool,  # 是否成功
                "method": str,    # 使用的方法
                "url_changed": bool,  # URL 是否变化
                "error": str      # 错误信息（如果失败）
            }
        """
        print(f"\n🎯 智能点击: {ref}")
        if element_info:
            print(f"   元素: {element_info.get('name', 'N/A')} ({element_info.get('role', 'N/A')})")
        
        # 记录点击前的 URL
        url_before = self._get_current_url()
        print(f"   点击前 URL: {url_before}")
        
        # 方法 1: JavaScript 直接点击
        print(f"\n   方法 1: JavaScript 直接点击...")
        result = self._js_click(ref)
        if result["success"]:
            time.sleep(2)  # 等待页面响应
            url_after = self._get_current_url()
            url_changed = url_after != url_before
            
            if url_changed:
                print(f"   ✅ 成功！URL 已变化: {url_after}")
                return {
                    "success": True,
                    "method": "js_click",
                    "url_changed": True,
                    "url_before": url_before,
                    "url_after": url_after
                }
            else:
                print(f"   ⚠️  点击执行了，但 URL 未变化")
        
        # 方法 2: 滚动到元素后 JavaScript 点击
        print(f"\n   方法 2: 滚动到元素后点击...")
        result = self._scroll_and_click(ref)
        if result["success"]:
            time.sleep(3)  # 等待页面响应
            url_after = self._get_current_url()
            url_changed = url_after != url_before
            
            if url_changed:
                print(f"   ✅ 成功！URL 已变化: {url_after}")
                return {
                    "success": True,
                    "method": "scroll_and_click",
                    "url_changed": True,
                    "url_before": url_before,
                    "url_after": url_after
                }
            else:
                print(f"   ⚠️  点击执行了，但 URL 未变化")
        
        # 方法 3: 获取 href 并直接导航（仅限链接）
        if element_info and element_info.get("role") == "link":
            print(f"\n   方法 3: 获取 href 并直接导航...")
            result = self._navigate_to_href(ref)
            if result["success"]:
                time.sleep(2)
                url_after = self._get_current_url()
                url_changed = url_after != url_before
                
                if url_changed:
                    print(f"   ✅ 成功！已导航到: {url_after}")
                    return {
                        "success": True,
                        "method": "navigate_to_href",
                        "url_changed": True,
                        "url_before": url_before,
                        "url_after": url_after
                    }
        
        # 方法 4: PinchTab 原生 click（最后尝试）
        print(f"\n   方法 4: PinchTab 原生 click...")
        result = self._pinchtab_click(ref)
        if result["success"]:
            time.sleep(3)
            url_after = self._get_current_url()
            url_changed = url_after != url_before
            
            if url_changed:
                print(f"   ✅ 成功！URL 已变化: {url_after}")
                return {
                    "success": True,
                    "method": "pinchtab_click",
                    "url_changed": True,
                    "url_before": url_before,
                    "url_after": url_after
                }
            else:
                print(f"   ⚠️  点击执行了，但 URL 未变化")
        
        # 所有方法都失败
        print(f"\n   ❌ 所有点击方法都失败")
        return {
            "success": False,
            "method": "none",
            "url_changed": False,
            "error": "All click methods failed"
        }
    
    def _get_current_url(self):
        """获取当前页面 URL"""
        try:
            # PinchTab 0.8.1 使用 /evaluate 端点
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/evaluate",
                json={"expression": "window.location.href"}
            )
            if response.status_code == 200:
                result = response.json()
                return result.get("result", "")
        except:
            pass
        return ""
    
    def _js_click(self, ref):
        """方法 1: JavaScript 直接点击"""
        try:
            # PinchTab 0.8.1 使用 /evaluate 端点而不是 action
            js_script = f"""
            Array.from(document.querySelectorAll('*')).find(el => el.getAttribute && el.getAttribute('ref') === '{ref}')?.click();
            true
            """
            
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/evaluate",
                json={"expression": js_script}
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("result") == True:
                    return {"success": True}
            
            return {"success": False, "error": "JS click failed"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _scroll_and_click(self, ref):
        """方法 2: 滚动到元素后点击"""
        try:
            # 先滚动到元素
            scroll_script = f"""
            (function() {{
                const element = document.querySelector('[ref="{ref}"]');
                if (!element) return false;
                element.scrollIntoView({{behavior: 'smooth', block: 'center'}});
                return true;
            }})();
            """
            
            # PinchTab 0.8.1 使用 /evaluate 端点
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/evaluate",
                json={"expression": scroll_script}
            )
            
            if response.status_code == 200:
                result = response.json().get("result")
                if result:
                    # 等待滚动完成
                    time.sleep(0.5)
                    
                    # 然后点击
                    click_script = f"""
                    (function() {{
                        const element = document.querySelector('[ref="{ref}"]');
                        if (!element) return false;
                        element.click();
                        return true;
                    }})();
                    """
                    
                    click_response = self.pinchtab_session.post(
                        f"{self.pinchtab_base_url}/tabs/{self.tab_id}/evaluate",
                        json={"expression": click_script}
                    )
                    
                    if click_response.status_code == 200:
                        click_result = click_response.json().get("result")
                        if click_result:
                            return {"success": True}
            
            return {"success": False, "error": "Scroll and click failed"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _navigate_to_href(self, ref):
        """方法 3: 获取 href 并直接导航（仅限链接）"""
        try:
            # 使用 /evaluate 端点获取 href
            js_script = f"""
            Array.from(document.querySelectorAll('a')).find(el => el.getAttribute && el.getAttribute('ref') === '{ref}')?.href
            """
            
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/evaluate",
                json={"expression": js_script}
            )
            
            if response.status_code == 200:
                href = response.json().get("result")
                
                if href and href.startswith("http"):
                    print(f"      获取到 href: {href}")
                    # 直接导航到目标 URL
                    nav_response = self.pinchtab_session.post(
                        f"{self.pinchtab_base_url}/tabs/{self.tab_id}/navigate",
                        json={"url": href}
                    )
                    
                    if nav_response.status_code == 200:
                        return {"success": True, "href": href}
            
            return {"success": False, "error": "No valid href found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _pinchtab_click(self, ref):
        """方法 4: PinchTab 原生 click API"""
        try:
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                json={
                    "kind": "click",
                    "ref": ref
                }
            )
            
            if response.status_code == 200:
                return {"success": True}
            
            return {"success": False, "error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def ensure_instance_healthy(self):
        """
        确保 PinchTab 实例健康
        如果实例不健康，自动清理并重新创建
        
        Returns:
            bool: 实例是否健康
        """
        try:
            # 检查实例是否能正常响应
            response = self.pinchtab_session.get(
                f"{self.pinchtab_base_url}/instances/{self.instance_id}/tabs",
                timeout=5
            )
            
            if response.status_code == 200:
                return True
            else:
                print(f"   ⚠️  实例响应异常: HTTP {response.status_code}")
        except Exception as e:
            print(f"   ⚠️  实例无法响应: {e}")
        
        # 实例不健康，尝试清理并重新创建
        print("   🔧 实例不健康，正在清理...")
        self._cleanup_and_recreate_instance()
        return True
    
    def _cleanup_and_recreate_instance(self):
        """清理不健康的实例并重新创建"""
        try:
            # 尝试删除旧实例
            if self.instance_id:
                try:
                    self.pinchtab_session.delete(
                        f"{self.pinchtab_base_url}/instances/{self.instance_id}"
                    )
                    print("   ✓ 旧实例已删除")
                except:
                    pass
            
            # 杀死僵尸 bridge 进程
            import subprocess
            try:
                subprocess.run(
                    ["pkill", "-f", "pinchtab.*bridge"],
                    capture_output=True
                )
                print("   ✓ Bridge 进程已清理")
            except:
                pass
            
            time.sleep(2)
            
            # 重新创建实例
            print("   🚀 重新创建实例...")
            response = self.pinchtab_session.post(
                f"{self.pinchtab_base_url}/instances/launch",
                json={
                    "name": "douyin_uploader",
                    "headless": False
                }
            )
            
            if response.status_code in [200, 201]:
                data = response.json()
                self.instance_id = data.get("id")
                print(f"   ✓ 新实例已创建: {self.instance_id}")
                
                # 重新获取标签页
                time.sleep(3)
                response = self.pinchtab_session.get(
                    f"{self.pinchtab_base_url}/instances/{self.instance_id}/tabs"
                )
                tabs = response.json()
                
                if tabs:
                    self.tab_id = tabs[0]["id"]
                else:
                    response = self.pinchtab_session.post(
                        f"{self.pinchtab_base_url}/instances/{self.instance_id}/tabs/open",
                        json={"url": "about:blank"}
                    )
                    self.tab_id = response.json()["id"]
                
                print(f"   ✓ 标签页已就绪: {self.tab_id}")
            else:
                print(f"   ❌ 创建实例失败: {response.status_code}")
        except Exception as e:
            print(f"   ❌ 清理和重建失败: {e}")
    
    def _execute_action(self, action, params):
        """执行 PinchTab 操作"""
        print(f"   🤖 执行: {action} {params}")
        
        try:
            if action == "navigate":
                response = self.pinchtab_session.post(
                    f"{self.pinchtab_base_url}/tabs/{self.tab_id}/navigate",
                    json={"url": params.get("url")}
                )
                return {"success": True}
            
            elif action == "click":
                response = self.pinchtab_session.post(
                    f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                    json={
                        "kind": "click",
                        "ref": params.get("ref")
                    }
                )
                return {"success": True}
            
            elif action == "type":
                response = self.pinchtab_session.post(
                    f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                    json={
                        "kind": "type",
                        "ref": params.get("ref"),
                        "text": params.get("text")
                    }
                )
                return {"success": True}
            
            elif action == "upload_file":
                # 使用 PinchTab 的 upload API（基于 CDP，隐蔽性强）
                file_path = params.get("file_path")
                selector = params.get("selector", "input[type='file']")
                
                import os
                
                # 转换为相对路径（PinchTab 不支持绝对路径）
                if os.path.isabs(file_path):
                    rel_path = os.path.relpath(file_path, os.getcwd())
                    print(f"      📁 转换路径: {file_path} → {rel_path}")
                else:
                    rel_path = file_path
                
                print(f"      📁 使用 PinchTab upload API")
                print(f"      📂 文件: {rel_path}")
                print(f"      🎯 选择器: {selector}")
                
                # 检查文件是否存在
                if not os.path.exists(rel_path):
                    print(f"      ❌ 文件不存在: {rel_path}")
                    return {"success": False, "error": "File not found"}
                
                # 获取文件大小
                file_size = os.path.getsize(rel_path)
                print(f"      📦 文件大小: {file_size / 1024 / 1024:.2f} MB")
                
                try:
                    # 调用 PinchTab upload API
                    response = self.pinchtab_session.post(
                        f"{self.pinchtab_base_url}/tabs/{self.tab_id}/upload",
                        json={
                            "paths": [rel_path],
                            "selector": selector
                        }
                    )
                    
                    if response.status_code == 200:
                        print(f"      ✅ 文件上传成功")
                        print(f"      ⏳ 等待页面处理...")
                        time.sleep(5)
                        return {"success": True}
                    else:
                        print(f"      ❌ 上传失败: {response.status_code}")
                        print(f"      响应: {response.text}")
                        return {"success": False, "error": f"HTTP {response.status_code}"}
                        
                except Exception as e:
                    print(f"      ❌ 上传异常: {e}")
                    return {"success": False, "error": str(e)}
            
            elif action == "scroll":
                direction = params.get("direction", "down")
                amount = params.get("amount", 500)
                scroll_y = amount if direction == "down" else -amount
                
                response = self.pinchtab_session.post(
                    f"{self.pinchtab_base_url}/tabs/{self.tab_id}/action",
                    json={
                        "kind": "evaluate",
                        "script": f"window.scrollBy(0, {scroll_y})"
                    }
                )
                return {"success": True}
            
            elif action == "wait":
                seconds = params.get("seconds", 2)
                time.sleep(seconds)
                return {"success": True}
            
            elif action == "screenshot":
                response = self.pinchtab_session.get(
                    f"{self.pinchtab_base_url}/tabs/{self.tab_id}/screenshot"
                )
                if response.status_code == 200:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    screenshot_file = Path(f"data/screenshots/step_{timestamp}.png")
                    screenshot_file.parent.mkdir(parents=True, exist_ok=True)
                    
                    import base64
                    screenshot_data = response.json()
                    if "base64" in screenshot_data:
                        image_data = base64.b64decode(screenshot_data["base64"])
                        with open(screenshot_file, 'wb') as f:
                            f.write(image_data)
                        print(f"      📸 截图: {screenshot_file}")
                return {"success": True}
            
            else:
                print(f"   ⚠️  未知操作: {action}")
                return {"success": False}
        
        except Exception as e:
            print(f"   ❌ 操作失败: {e}")
            return {"success": False, "error": str(e)}
    
    def _add_message(self, role, content):
        """添加消息到对话历史"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def _save_conversation(self):
        """保存对话历史到文件，并生成用户友好的报告"""
        # 保存原始 JSON
        with open(self.conversation_file, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_history, f, indent=2, ensure_ascii=False)
        
        # 生成用户友好的报告
        try:
            report_file = self.conversation_file.parent.parent / "reports" / f"{self.conversation_file.stem}.md"
            report_file.parent.mkdir(parents=True, exist_ok=True)
            
            # 调用报告生成器
            import subprocess
            subprocess.run([
                "python3", "report_generator.py",
                str(self.conversation_file),
                str(report_file)
            ], capture_output=True)
        except Exception as e:
            print(f"   ⚠️  生成报告失败: {e}")
