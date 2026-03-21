"""
PinchTab 浏览器客户端
"""

import time
import requests
from typing import Optional, Dict, List, Any


class PinchTabClient:
    """PinchTab 浏览器控制客户端"""
    
    def __init__(self, base_url: str = "http://localhost:9867"):
        self.base_url = base_url
        self.session = requests.Session()
        self.instance_id: Optional[str] = None
        self.tab_id: Optional[str] = None
        self.profile_name: Optional[str] = None
        self._should_cleanup = False  # 标记是否需要清理实例
    
    def connect(self, profile_name: str = "douyin_uploader", headless: bool = False) -> bool:
        """连接或创建 PinchTab 实例"""
        print(f"\n🔗 连接到 PinchTab...")
        
        try:
            # 检查服务
            response = self.session.get(f"{self.base_url}/instances", timeout=5)
            instances = response.json()
            
            # 优先查找运行中的实例
            running_instance = None
            for inst in instances:
                if inst.get("profileName") == profile_name and inst.get("status") == "running":
                    running_instance = inst
                    break
            
            # 如果找到运行中的实例，验证健康状态
            if running_instance:
                self.instance_id = running_instance["id"]
                self.profile_name = running_instance.get("profileName")
                print(f"   找到运行中的实例: {self.instance_id}")
                
                # 验证实例健康
                test_response = self.session.get(
                    f"{self.base_url}/instances/{self.instance_id}/tabs",
                    timeout=15
                )
                if test_response.status_code != 200:
                    print(f"   ⚠️  实例无法访问，将创建新实例")
                    # 尝试先删除不可访问实例，避免同名 launch 触发 409
                    try:
                        self.session.delete(
                            f"{self.base_url}/instances/{self.instance_id}",
                            timeout=10
                        )
                    except Exception:
                        pass
                    self.instance_id = None
            else:
                # 没有运行中的实例，查找任何匹配的实例
                for inst in instances:
                    if inst.get("profileName") == profile_name:
                        self.instance_id = inst["id"]
                        status = inst.get("status", "unknown")
                        print(f"   找到实例: {self.instance_id} (状态: {status})")
                        
                        if status != "running":
                            print(f"   ⚠️  实例状态异常，将创建新实例")
                            self.instance_id = None
                        break
            
            # 创建新实例
            if not self.instance_id:
                print(f"   🆕 创建新实例...")
                response = self.session.post(
                    f"{self.base_url}/instances/launch",
                    json={"name": profile_name, "headless": headless},
                    timeout=15
                )
                
                if response.status_code in [200, 201]:
                    self.instance_id = response.json()["id"]
                    self._should_cleanup = True  # 标记为需要清理
                    print(f"   ✅ 新实例: {self.instance_id}")
                    time.sleep(5)
                elif response.status_code == 409:
                    # 常见于同 profile 已存在实例；回查并复用运行中的实例
                    print(f"   ⚠️  创建冲突(409)，尝试复用已有实例...")
                    refresh = self.session.get(f"{self.base_url}/instances", timeout=10)
                    if refresh.status_code == 200:
                        refreshed_instances = refresh.json()
                        reused_instance = None
                        for inst in refreshed_instances:
                            if inst.get("profileName") == profile_name and inst.get("status") == "running":
                                reused_instance = inst
                                break
                        if reused_instance:
                            self.instance_id = reused_instance["id"]
                            self.profile_name = reused_instance.get("profileName")
                            print(f"   ✅ 已复用实例: {self.instance_id}")
                        else:
                            print(f"   ❌ 409 后仍未找到可复用实例")
                            return False
                    else:
                        print(f"   ❌ 409 后刷新实例列表失败: {refresh.status_code}")
                        return False
                else:
                    print(f"   ❌ 创建实例失败: {response.status_code}")
                    return False
            
            # 获取标签页
            response = self.session.get(
                f"{self.base_url}/instances/{self.instance_id}/tabs",
                timeout=15
            )
            
            if response.status_code != 200:
                print(f"   ⚠️  无法获取标签页，删除旧实例并用原 profile 重建...")
                # 删除有问题的实例
                try:
                    self.session.delete(
                        f"{self.base_url}/instances/{self.instance_id}",
                        timeout=10
                    )
                    print(f"   🗑️  已删除旧实例")
                    time.sleep(3)  # 等待删除完成
                except Exception as e:
                    print(f"   ⚠️  删除旧实例失败: {e}")
                
                # 用原 profile 重新创建（保留登录状态）
                launch_resp = self.session.post(
                    f"{self.base_url}/instances/launch",
                    json={"name": profile_name, "headless": headless},
                    timeout=15
                )
                
                # 如果还是 409，再次尝试复用
                if launch_resp.status_code == 409:
                    print(f"   ⚠️  仍然冲突(409)，等待后再次尝试复用...")
                    time.sleep(2)
                    refresh = self.session.get(f"{self.base_url}/instances", timeout=10)
                    if refresh.status_code == 200:
                        for inst in refresh.json():
                            if inst.get("profileName") == profile_name and inst.get("status") == "running":
                                self.instance_id = inst["id"]
                                self.profile_name = profile_name
                                print(f"   ✅ 复用实例: {self.instance_id}")
                                # 重新获取标签页
                                response = self.session.get(
                                    f"{self.base_url}/instances/{self.instance_id}/tabs",
                                    timeout=15
                                )
                                if response.status_code != 200:
                                    print(f"   ❌ 复用实例仍无法获取标签页")
                                    return False
                                break
                        else:
                            print(f"   ❌ 未找到可复用实例")
                            return False
                    else:
                        print(f"   ❌ 刷新实例列表失败")
                        return False
                elif launch_resp.status_code in [200, 201]:
                    self.instance_id = launch_resp.json()["id"]
                    self.profile_name = profile_name
                    self._should_cleanup = True  # 标记为需要清理
                    print(f"   ✅ 重建实例: {self.instance_id} (profile: {profile_name})")
                    time.sleep(5)
                    response = self.session.get(
                        f"{self.base_url}/instances/{self.instance_id}/tabs",
                        timeout=15
                    )
                    if response.status_code != 200:
                        print(f"   ❌ 重建实例仍无法获取标签页")
                        return False
                else:
                    print(f"   ❌ 重建实例失败: {launch_resp.status_code}")
                    return False
            
            tabs = response.json()
            
            if tabs and len(tabs) > 0:
                self.tab_id = tabs[0]["id"]
                if not self.profile_name:
                    self.profile_name = profile_name
                print(f"   ✅ 标签页: {self.tab_id}")
            else:
                print(f"   ❌ 没有标签页")
                return False
            
            # 加载 cookies（如果存在）
            self._load_cookies_if_exists(profile_name)
            
            return True
            
        except Exception as e:
            print(f"   ❌ 连接失败: {e}")
            return False
    
    def _load_cookies_if_exists(self, profile_name: str):
        """加载保存的 cookies（如果存在）"""
        from pathlib import Path
        import json
        
        cookies_file = Path(f"data/sessions/{profile_name}_cookies.json")
        if not cookies_file.exists():
            # 尝试旧的命名方式
            cookies_file = Path("data/sessions/douyin_cookies.json")
        
        if cookies_file.exists():
            try:
                print(f"   🍪 加载 cookies: {cookies_file.name}")
                with open(cookies_file, 'r', encoding='utf-8') as f:
                    cookies = json.load(f)
                
                # 设置 cookies
                response = self.session.post(
                    f"{self.base_url}/tabs/{self.tab_id}/cookies",
                    json=cookies,
                    timeout=10
                )
                
                if response.status_code == 200:
                    print(f"   ✅ Cookies 已加载（{len(cookies)} 个）")
                else:
                    print(f"   ⚠️  Cookies 加载失败: HTTP {response.status_code}")
            except Exception as e:
                print(f"   ⚠️  Cookies 加载异常: {e}")
        else:
            print(f"   ℹ️  未找到 cookies 文件，将使用未登录状态")
    
    def navigate(self, url: str, wait_seconds: int = 3) -> bool:
        """导航到指定 URL"""
        try:
            response = self.session.post(
                f"{self.base_url}/tabs/{self.tab_id}/navigate",
                json={"url": url},
                timeout=15
            )
            
            if response.status_code == 200:
                time.sleep(wait_seconds)
                return True
            return False
            
        except Exception as e:
            print(f"   ⚠️  导航失败: {e}")
            return False
    
    def get_page_text(self) -> Dict[str, Any]:
        """获取页面文本内容"""
        try:
            response = self.session.get(
                f"{self.base_url}/tabs/{self.tab_id}/text",
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            return {}
            
        except Exception as e:
            print(f"   ⚠️  获取页面文本失败: {e}")
            return {}
    
    def get_snapshot(self) -> Dict[str, Any]:
        """获取页面快照（元素树）"""
        try:
            response = self.session.get(
                f"{self.base_url}/tabs/{self.tab_id}/snapshot",
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            return {}
            
        except Exception as e:
            print(f"   ⚠️  获取页面快照失败: {e}")
            return {}
    
    def click(self, ref: str) -> bool:
        """点击元素"""
        try:
            response = self.session.post(
                f"{self.base_url}/tabs/{self.tab_id}/action",
                json={"kind": "click", "ref": ref},
                timeout=5
            )
            return response.status_code == 200
            
        except Exception as e:
            print(f"   ⚠️  点击失败: {e}")
            return False
    
    def type_text(self, ref: str, text: str) -> bool:
        """输入文本"""
        try:
            response = self.session.post(
                f"{self.base_url}/tabs/{self.tab_id}/action",
                json={"kind": "type", "ref": ref, "text": text},
                timeout=5
            )
            return response.status_code == 200
            
        except Exception as e:
            print(f"   ⚠️  输入失败: {e}")
            return False
    
    def press_key(self, key: str) -> bool:
        """按键"""
        try:
            response = self.session.post(
                f"{self.base_url}/tabs/{self.tab_id}/action",
                json={"kind": "press", "key": key},
                timeout=5
            )
            return response.status_code == 200
            
        except Exception as e:
            print(f"   ⚠️  按键失败: {e}")
            return False
    
    def screenshot(self, quality: int = 80) -> Optional[str]:
        """截图（返回 base64）"""
        try:
            response = self.session.get(
                f"{self.base_url}/tabs/{self.tab_id}/screenshot",
                params={"quality": quality},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("base64")
            return None
            
        except Exception as e:
            print(f"   ⚠️  截图失败: {e}")
            return None
    
    def smart_click(self, ref: str, element_info: Optional[Dict] = None) -> Dict[str, Any]:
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
            element_name = element_info.get("name", "")
            result = self._navigate_to_href(ref, element_name)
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
    
    def _get_current_url(self) -> str:
        """获取当前页面 URL"""
        try:
            response = self.session.post(
                f"{self.base_url}/tabs/{self.tab_id}/evaluate",
                json={"expression": "window.location.href"},
                timeout=5
            )
            if response.status_code == 200:
                result = response.json()
                return result.get("result", "")
        except:
            pass
        return ""
    
    def _js_click(self, ref: str) -> Dict[str, Any]:
        """方法 1: JavaScript 直接点击"""
        try:
            js_script = f"""
            Array.from(document.querySelectorAll('*')).find(el => el.getAttribute && el.getAttribute('ref') === '{ref}')?.click();
            true
            """
            
            response = self.session.post(
                f"{self.base_url}/tabs/{self.tab_id}/evaluate",
                json={"expression": js_script},
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("result") == True:
                    return {"success": True}
            
            return {"success": False, "error": "JS click failed"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _scroll_and_click(self, ref: str) -> Dict[str, Any]:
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
            
            response = self.session.post(
                f"{self.base_url}/tabs/{self.tab_id}/evaluate",
                json={"expression": scroll_script},
                timeout=5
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
                    
                    click_response = self.session.post(
                        f"{self.base_url}/tabs/{self.tab_id}/evaluate",
                        json={"expression": click_script},
                        timeout=5
                    )
                    
                    if click_response.status_code == 200:
                        click_result = click_response.json().get("result")
                        if click_result:
                            return {"success": True}
            
            return {"success": False, "error": "Scroll and click failed"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _navigate_to_href(self, ref: str, element_name: str = "") -> Dict[str, Any]:
        """方法 3: 获取 href 并直接导航（仅限链接）"""
        try:
            # 使用元素名称来查找链接（更可靠）
            if element_name:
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
            else:
                # 备用方案：尝试通过 ref 属性查找（可能不工作）
                js_script = f"""
                Array.from(document.querySelectorAll('a')).find(el => el.getAttribute && el.getAttribute('ref') === '{ref}')?.href
                """
            
            response = self.session.post(
                f"{self.base_url}/tabs/{self.tab_id}/evaluate",
                json={"expression": js_script},
                timeout=5
            )
            
            if response.status_code == 200:
                href = response.json().get("result")
                
                print(f"      调试: 获取到的 href = {href}")
                
                if href and href.startswith("http"):
                    print(f"      获取到 href: {href}")
                    # 直接导航到目标 URL
                    nav_response = self.session.post(
                        f"{self.base_url}/tabs/{self.tab_id}/navigate",
                        json={"url": href},
                        timeout=15
                    )
                    
                    if nav_response.status_code == 200:
                        return {"success": True, "href": href}
                else:
                    print(f"      调试: href 无效或不是 http 开头")
            
            return {"success": False, "error": "No valid href found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _pinchtab_click(self, ref: str) -> Dict[str, Any]:
        """方法 4: PinchTab 原生 click API"""
        try:
            response = self.session.post(
                f"{self.base_url}/tabs/{self.tab_id}/action",
                json={"kind": "click", "ref": ref},
                timeout=5
            )
            
            if response.status_code == 200:
                return {"success": True}
            
            return {"success": False, "error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def cleanup(self):
        """清理实例（任务完成后调用）"""
        if not self.instance_id:
            return
        
        if not self._should_cleanup:
            print(f"   ℹ️  复用的实例，不清理")
            return
        
        try:
            print(f"\n🧹 清理实例: {self.instance_id}")
            response = self.session.delete(
                f"{self.base_url}/instances/{self.instance_id}",
                timeout=10
            )
            
            if response.status_code in [200, 204]:
                print(f"   ✅ 实例已删除")
            else:
                # 如果删除失败，尝试停止
                print(f"   ⚠️  删除失败，尝试停止...")
                stop_response = self.session.post(
                    f"{self.base_url}/instances/{self.instance_id}/stop",
                    timeout=10
                )
                if stop_response.status_code == 200:
                    print(f"   ✅ 实例已停止")
                else:
                    print(f"   ⚠️  停止失败: HTTP {stop_response.status_code}")
        except Exception as e:
            print(f"   ⚠️  清理失败: {e}")
        finally:
            self.instance_id = None
            self.tab_id = None
            self._should_cleanup = False
    
    def __enter__(self):
        """支持 with 语句"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出时自动清理"""
        self.cleanup()
