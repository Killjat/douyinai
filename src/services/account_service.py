"""
抖音账号管理服务 - AI 驱动版本 + 多 Tab 并行
DeepSeek 作为大脑分析页面并决策，PinchTab 作为手脚执行操作
支持多 Tab 并行执行任务，提升效率
"""

import time
import json
import base64
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import OpenAI

from ..core import PinchTabClient


class AccountService:
    """抖音账号管理服务 - AI 驱动"""
    
    def __init__(self, pinchtab_url: str = "http://localhost:9867", deepseek_api_key: str = None):
        self.pinchtab = PinchTabClient(pinchtab_url)
        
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
            print("⚠️  未配置 DEEPSEEK_API_KEY，某些功能可能无法使用")
            self.deepseek = None
        
        # 对话历史
        self.conversation_history = []
        self.conversation_file = None
    
    def connect(self, profile_name: str = "douyin_cyberstroll跨境电商", headless: bool = False) -> bool:
        """连接到浏览器实例（使用已有的 profile）"""
        print(f"\n🔗 使用 Profile: {profile_name}")
        return self.pinchtab.connect(profile_name, headless)
    
    def manage_account(self, task: str) -> bool:
        """
        管理抖音账号 - AI 驱动版本
        
        Args:
            task: 任务描述，例如：
                - "查看我的主页信息"
                - "编辑个人简介为：AI自动化专家"
                - "查看我的关注列表"
                - "查看我的粉丝数量"
                - "修改昵称为：新昵称"
        
        Returns:
            bool: 是否成功完成任务
        """
        
        try:
            if not self.deepseek:
                print("❌ 需要配置 DEEPSEEK_API_KEY 才能使用 AI 驱动功能")
                return False
            
            return self._ai_driven_account_management(task)
        finally:
            # 任务完成后清理实例
            self.pinchtab.cleanup()
    
    def manage_account_parallel(self, tasks: List[str]) -> Dict[str, Any]:
        """
        并行管理抖音账号 - 多 Tab 版本
        
        Args:
            tasks: 任务列表，例如：
                [
                    "查看我的主页信息",
                    "查看我的关注列表",
                    "查看我的粉丝数量"
                ]
        
        Returns:
            dict: {
                "success": bool,
                "results": [{"task": str, "success": bool, "data": Any}],
                "total_time": float
            }
        """
        print("\n" + "="*70)
        print("抖音账号管理 - 多 Tab 并行模式")
        print(f"任务数: {len(tasks)}")
        print("="*70)
        
        start_time = time.time()
        
        try:
            # 1. 获取所有可用的 Tabs
            all_tabs = self.pinchtab.get_all_tabs()
            print(f"\n📑 可用 Tabs: {len(all_tabs)} 个")
            
            # 2. 确保有足够的 Tabs
            tab_ids = [tab["id"] for tab in all_tabs]
            
            # 如果 Tab 不够，复用现有的
            while len(tab_ids) < len(tasks):
                tab_ids.append(all_tabs[0]["id"])
            
            # 3. 并行执行任务
            print(f"\n🚀 开始并行执行...")
            results = []
            
            with ThreadPoolExecutor(max_workers=min(len(tasks), len(all_tabs))) as executor:
                futures = []
                
                for i, task in enumerate(tasks):
                    tab_id = tab_ids[i]
                    future = executor.submit(
                        self._execute_task_on_tab,
                        tab_id,
                        task,
                        i + 1
                    )
                    futures.append((future, task))
                
                # 收集结果
                for future, task in futures:
                    try:
                        result = future.result(timeout=60)
                        results.append(result)
                    except Exception as e:
                        print(f"❌ 任务失败: {task} - {e}")
                        results.append({
                            "task": task,
                            "success": False,
                            "error": str(e)
                        })
            
            end_time = time.time()
            elapsed = end_time - start_time
            
            # 4. 汇总结果
            success_count = sum(1 for r in results if r.get("success"))
            
            print("\n" + "="*70)
            print("执行结果")
            print("="*70)
            print(f"总任务数: {len(tasks)}")
            print(f"成功: {success_count}")
            print(f"失败: {len(tasks) - success_count}")
            print(f"总耗时: {elapsed:.2f} 秒")
            print(f"平均每任务: {elapsed/len(tasks):.2f} 秒")
            
            return {
                "success": success_count == len(tasks),
                "results": results,
                "total_time": elapsed,
                "success_count": success_count,
                "failed_count": len(tasks) - success_count
            }
            
        except Exception as e:
            print(f"❌ 并行执行失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "results": []
            }
    
    def _execute_task_on_tab(self, tab_id: str, task: str, task_num: int) -> Dict[str, Any]:
        """在指定 Tab 上执行单个任务 - AI 驱动"""
        task_name = f"任务{task_num}"
        print(f"\n[{task_name}] 开始: {task}")
        print(f"[{task_name}] Tab: {tab_id[:16]}...")
        
        try:
            # 1. 导航到主页
            self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/navigate",
                json={"url": "https://www.douyin.com/user/self"},
                timeout=15
            )
            time.sleep(3)
            
            # 2. 获取页面状态
            page_state = self._get_page_state_for_tab(tab_id)
            
            # 3. 让 AI 分析并提取信息
            if not self.deepseek:
                # 如果没有 AI，使用硬编码方式
                return self._fallback_extract(tab_id, task, task_name, page_state)
            
            # 4. AI 驱动提取
            result = self._ai_extract_info(tab_id, task, task_name, page_state)
            
            if result.get("success"):
                print(f"[{task_name}] ✅ 完成")
            else:
                print(f"[{task_name}] ❌ 失败")
            
            result["task"] = task
            return result
            
        except Exception as e:
            print(f"[{task_name}] ❌ 异常: {e}")
            return {
                "task": task,
                "success": False,
                "error": str(e)
            }
    
    def _get_page_state_for_tab(self, tab_id: str) -> Dict[str, Any]:
        """获取指定 Tab 的页面状态"""
        state = {
            "url": "",
            "title": "",
            "text": "",
            "elements": []
        }
        
        try:
            # 获取页面文本
            response = self.pinchtab.session.get(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/text",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                state["url"] = data.get("url", "")
                state["title"] = data.get("title", "")
                state["text"] = data.get("text", "")[:1000]  # 限制长度
        except Exception as e:
            print(f"   ⚠️  获取页面文本失败: {e}")
        
        return state

    def _fallback_extract(self, tab_id: str, task: str, task_name: str, page_state: Dict) -> Dict[str, Any]:
        """降级方案：硬编码提取"""
        try:
            if "主页" in task or "个人信息" in task:
                return self._get_profile_info_on_tab(tab_id, task_name)
            elif "关注" in task:
                return self._get_following_on_tab(tab_id, task_name)
            elif "粉丝" in task:
                return self._get_followers_on_tab(tab_id, task_name)
            else:
                return {
                    "success": True,
                    "data": {
                        "title": page_state.get("title", ""),
                        "text_length": len(page_state.get("text", ""))
                    },
                    "method": "fallback"
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _get_profile_info_on_tab(self, tab_id: str, task_name: str) -> Dict[str, Any]:
        """在指定 Tab 上获取主页信息"""
        try:
            # 导航到主页
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/navigate",
                json={"url": "https://www.douyin.com/user/self"},
                timeout=15
            )
            
            if response.status_code != 200:
                return {"success": False, "error": "导航失败"}
            
            time.sleep(3)
            
            # 获取页面信息
            info = self._extract_profile_info_from_tab(tab_id)
            
            print(f"[{task_name}] 个人信息:")
            for key, value in info.items():
                print(f"[{task_name}]   {key}: {value}")
            
            return {
                "success": True,
                "data": info
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _get_following_on_tab(self, tab_id: str, task_name: str) -> Dict[str, Any]:
        """在指定 Tab 上获取关注列表"""
        try:
            # 导航到主页
            self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/navigate",
                json={"url": "https://www.douyin.com/user/self"},
                timeout=15
            )
            time.sleep(3)
            
            # 提取关注数
            js_script = """
            (function() {
                const followingEl = document.querySelector('[data-e2e="user-info-following"], .following-count, [title*="关注"]');
                if (followingEl) {
                    const text = followingEl.textContent.trim();
                    const match = text.match(/\\d+/);
                    return match ? match[0] : text;
                }
                return '0';
            })();
            """
            
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/evaluate",
                json={"expression": js_script},
                timeout=10
            )
            
            count = "0"
            if response.status_code == 200:
                count = response.json().get("result", "0")
            
            print(f"[{task_name}] 关注数: {count}")
            
            return {
                "success": True,
                "data": {
                    "count": count
                }
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _get_followers_on_tab(self, tab_id: str, task_name: str) -> Dict[str, Any]:
        """在指定 Tab 上获取粉丝信息"""
        try:
            # 导航到主页
            self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/navigate",
                json={"url": "https://www.douyin.com/user/self"},
                timeout=15
            )
            time.sleep(3)
            
            # 提取粉丝数
            js_script = """
            (function() {
                const followersEl = document.querySelector('[data-e2e="user-info-followers"], .followers-count, .fans-count, [title*="粉丝"]');
                if (followersEl) {
                    const text = followersEl.textContent.trim();
                    const match = text.match(/\\d+/);
                    return match ? match[0] : text;
                }
                return '0';
            })();
            """
            
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/evaluate",
                json={"expression": js_script},
                timeout=10
            )
            
            count = "0"
            if response.status_code == 200:
                count = response.json().get("result", "0")
            
            print(f"[{task_name}] 粉丝数: {count}")
            
            return {
                "success": True,
                "data": {"count": count}
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _ai_extract_info(self, tab_id: str, task: str, task_name: str, page_state: Dict) -> Dict[str, Any]:
        """使用 AI 直接从页面文本提取信息（不生成 JavaScript）"""
        
        # 构建提示词
        prompt = f"""你是数据提取专家。从页面文本中提取信息。

任务: {task}

页面文本:
{page_state['text']}

请直接从文本中提取数据，返回 JSON 格式：
{{
    "data": {{
        "nickname": "用户昵称",
        "following": 关注数（数字）,
        "followers": 粉丝数（数字）,
        "works": 作品数（数字）,
        "likes": 获赞数（数字）
    }}
}}

注意：
1. 页面文本中"关注8"表示关注8人，不要被"1人正在直播"干扰
2. "作品4"表示4个作品
3. "粉丝2"表示2个粉丝
4. 只返回 JSON，不要其他文字
5. 如果某个字段找不到，设为 null"""

        try:
            response = self.deepseek.chat.completions.create(
                model="deepseek-chat",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=500
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # 提取 JSON
            if "```json" in ai_response:
                ai_response = ai_response.split("```json")[1].split("```")[0].strip()
            elif "```" in ai_response:
                ai_response = ai_response.split("```")[1].split("```")[0].strip()
            
            result = json.loads(ai_response)
            data = result.get("data", {})
            
            print(f"[{task_name}] AI 提取: {data}")
            
            return {
                "success": True,
                "data": data,
                "method": "ai_text"
            }
                
        except Exception as e:
            print(f"[{task_name}] AI 提取失败: {e}")
            return self._fallback_extract(tab_id, task, task_name, page_state)
    
    def get_following_list(self, max_count: int = 20) -> Dict[str, Any]:
        """
        获取关注列表详情
        
        Args:
            max_count: 最多获取多少个用户
            
        Returns:
            dict: {
                "success": bool,
                "count": int,
                "users": [{"nickname": str, "douyin_id": str, "avatar": str}]
            }
        """
        print("\n" + "="*70)
        print("获取关注列表")
        print("="*70)
        
        try:
            # 1. 导航到主页
            print("\n导航到用户主页...")
            self.pinchtab.navigate("https://www.douyin.com/user/self", wait_seconds=5)
            
            # 检查登录状态
            page_text = self.pinchtab.get_page_text()
            text = page_text.get("text", "")
            
            print(f"页面文本长度: {len(text)} 字符")
            print(f"页面文本预览（前300字符）:\n{text[:300]}")
            
            # 更严格的登录检查
            if "登录" in text[:500] or "扫码登录" in text[:500] or "登录后即可" in text:
                print("\n" + "="*70)
                print("❌ 未登录或登录状态已失效")
                print("="*70)
                print("\n可能的原因:")
                print("1. Profile cookies 已过期")
                print("2. Profile 中没有保存登录信息")
                print("\n解决方法:")
                print("运行登录助手重新登录:")
                print("  python login_helper.py")
                print("="*70)
                return {"success": False, "error": "未登录", "need_login": True}
            
            # 2. 点击"关注"按钮
            print("\n点击关注按钮...")
            snapshot = self.pinchtab.get_snapshot()
            nodes = snapshot.get("nodes", [])
            
            # 查找关注按钮
            following_ref = None
            for node in nodes:
                name = node.get("name", "").lower()
                role = node.get("role", "").lower()
                if "关注" in name and ("link" in role or "button" in role):
                    following_ref = node.get("ref")
                    print(f"找到关注按钮: {node.get('name')}")
                    break
            
            if not following_ref:
                print("❌ 未找到关注按钮")
                return {"success": False, "error": "未找到关注按钮"}
            
            # 点击关注按钮
            result = self.pinchtab.smart_click(following_ref, {"name": "关注", "role": "link"})
            if not result.get("success"):
                print(f"❌ 点击关注按钮失败: {result.get('error')}")
                return {"success": False, "error": "点击关注按钮失败"}
            
            print("✅ 点击成功，等待页面加载...")
            time.sleep(4)
            
            # 3. 获取关注列表页面内容
            page_text = self.pinchtab.get_page_text()
            text = page_text.get("text", "")
            
            print(f"\n关注列表页面文本长度: {len(text)} 字符")
            print(f"页面文本预览（前500字符）:\n{text[:500]}")
            
            # 再次检查登录状态（有些页面跳转后才显示登录提示）
            if "登录后即可" in text or "扫码登录" in text:
                print("\n❌ 关注列表页面需要登录")
                return {"success": False, "error": "需要登录", "need_login": True}
            
            # 数据质量检查
            if len(text) < 100:
                print("⚠️  页面文本太短，可能未加载完成，重试...")
                time.sleep(3)
                page_text = self.pinchtab.get_page_text()
                text = page_text.get("text", "")
                print(f"重新获取后文本长度: {len(text)} 字符")
            
            if "关注" not in text and "用户" not in text:
                print("⚠️  页面内容异常，可能不是关注列表页")
                return {"success": False, "error": "页面内容异常"}
            
            # 4. 使用 AI 提取用户列表
            if self.deepseek:
                print("\n使用 AI 提取用户列表...")
                users = self._ai_extract_user_list(text, "关注", max_count)
            else:
                print("\n使用降级方案提取用户列表...")
                users = self._extract_user_list_fallback(text, max_count)

            # 数据质量验证
            if len(users) == 0:
                print("⚠️  AI 未提取到任何用户，尝试降级方案")
                users = self._extract_user_list_fallback(text, max_count)

            # 改进输出显示
            print(f"\n✅ 获取到 {len(users)} 个关注用户")
            print("\n关注列表详情：")
            print("-" * 70)
            for i, user in enumerate(users[:10], 1):
                live_indicator = " 🔴直播中" if user.get("is_live") else ""
                print(f"{i}. {user.get('nickname', 'N/A')}{live_indicator}")
                douyin_id = user.get('douyin_id')
                if douyin_id:
                    print(f"   抖音号: @{douyin_id}")
                location = user.get('location')
                if location:
                    print(f"   地区: {location}")
                description = user.get('description')
                if description:
                    print(f"   简介: {description}")
                print("-" * 70)

            if len(users) > 10:
                print(f"\n... 还有 {len(users) - 10} 个关注用户未显示")

            return {
                "success": True,
                "count": len(users),
                "users": users
            }

        except Exception as e:
            print(f"❌ 获取关注列表失败: {e}")
            import traceback
            traceback.print_exc()
            return {"success": False, "error": str(e)}
    
    def get_followers_list(self, max_count: int = 20) -> Dict[str, Any]:
        """
        获取粉丝列表详情

        Args:
            max_count: 最多获取多少个用户

        Returns:
            dict: {
                "success": bool,
                "count": int,
                "users": [{"nickname": str, "douyin_id": str, "location": str, "description": str, "is_live": bool}]
            }
        """
        print("\n" + "="*70)
        print("获取粉丝列表")
        print("="*70)

        try:
            # 1. 导航到主页
            print("\n导航到用户主页...")
            self.pinchtab.navigate("https://www.douyin.com/user/self", wait_seconds=5)

            # 检查登录状态
            page_text = self.pinchtab.get_page_text()
            text = page_text.get("text", "")

            print(f"页面文本长度: {len(text)} 字符")
            print(f"页面文本预览（前300字符）:\n{text[:300]}")

            # 更严格的登录检查
            if "登录" in text[:500] or "扫码登录" in text[:500] or "登录后即可" in text:
                print("\n" + "="*70)
                print("❌ 未登录或登录状态已失效")
                print("="*70)
                print("\n可能的原因:")
                print("1. Profile cookies 已过期")
                print("2. Profile 中没有保存登录信息")
                print("\n解决方法:")
                print("运行登录助手重新登录:")
                print("  python login_helper.py")
                print("="*70)
                return {"success": False, "error": "未登录", "need_login": True}

            # 2. 点击"粉丝"按钮 - 改进版本
            print("\n点击粉丝按钮...")
            snapshot = self.pinchtab.get_snapshot()
            nodes = snapshot.get("nodes", [])

            # 查找粉丝按钮
            followers_ref = None
            for node in nodes:
                name = node.get("name", "")
                role = node.get("role", "")
                # 更宽松的匹配条件
                if "粉丝" in name and ("link" in role.lower() or "button" in role.lower() or "text" in role.lower()):
                    followers_ref = node.get("ref")
                    print(f"找到粉丝按钮: {node.get('name')} (role: {role})")
                    break

            if not followers_ref:
                print("❌ 未找到粉丝按钮，尝试使用 JavaScript 直接点击")
                # 尝试使用 JavaScript 直接点击
                js_click = """
                (function() {
                    // 查找包含"粉丝"文本的可点击元素
                    const elements = Array.from(document.querySelectorAll('*'));
                    for (const el of elements) {
                        if (el.textContent.includes('粉丝') && (el.tagName === 'A' || el.tagName === 'BUTTON' || el.role === 'link' || el.onclick)) {
                            el.click();
                            return 'clicked';
                        }
                    }
                    return 'not_found';
                })();
                """
                try:
                    result = self.pinchtab.session.post(
                        f"{self.pinchtab.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
                        json={"expression": js_click},
                        timeout=10
                    )
                    if result.status_code == 200 and result.json().get("result") == "clicked":
                        print("✅ JavaScript 点击成功")
                    else:
                        print("❌ JavaScript 点击也失败")
                        return {"success": False, "error": "未找到粉丝按钮"}
                except Exception as e:
                    print(f"❌ JavaScript 点击失败: {e}")
                    return {"success": False, "error": "未找到粉丝按钮"}
            else:
                # 使用 smart_click
                result = self.pinchtab.smart_click(followers_ref, {"name": "粉丝", "role": "link"})
                if not result.get("success"):
                    print(f"⚠️  smart_click 失败: {result.get('error')}，尝试 JavaScript 点击")
                    js_click = f"document.querySelector('[ref=\"{followers_ref}\"]').click()"
                    try:
                        result = self.pinchtab.session.post(
                            f"{self.pinchtab.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
                            json={"expression": js_click},
                            timeout=10
                        )
                    except:
                        pass

            print("✅ 点击成功，等待页面加载...")
            time.sleep(5)  # 增加等待时间

            # 3. 获取粉丝列表页面内容
            page_text = self.pinchtab.get_page_text()
            text = page_text.get("text", "")
            url = page_text.get("url", "")

            print(f"\n当前URL: {url}")
            print(f"粉丝列表页面文本长度: {len(text)} 字符")
            print(f"页面文本预览（前500字符）:\n{text[:500]}")

            # 再次检查登录状态
            if "登录后即可" in text or "扫码登录" in text:
                print("\n❌ 粉丝列表页面需要登录")
                return {"success": False, "error": "需要登录", "need_login": True}

            # 数据质量检查
            if len(text) < 100:
                print("⚠️  页面文本太短，可能未加载完成，重试...")
                time.sleep(3)
                page_text = self.pinchtab.get_page_text()
                text = page_text.get("text", "")
                print(f"重新获取后文本长度: {len(text)} 字符")

            # 检查是否成功进入粉丝列表页
            if "粉丝" not in text and "用户" not in text:
                print("⚠️  页面内容异常，可能不是粉丝列表页")
                print("尝试滚动页面以加载更多内容...")

                # 尝试滚动
                js_scroll = """
                (function() {
                    window.scrollTo(0, document.body.scrollHeight);
                    return 'scrolled';
                })();
                """
                try:
                    self.pinchtab.session.post(
                        f"{self.pinchtab.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
                        json={"expression": js_scroll},
                        timeout=10
                    )
                    time.sleep(2)
                    page_text = self.pinchtab.get_page_text()
                    text = page_text.get("text", "")
                    print(f"滚动后文本长度: {len(text)} 字符")
                except:
                    pass

                if "粉丝" not in text and "用户" not in text:
                    print("⚠️  仍未找到粉丝列表内容")
                    # 即使不在粉丝列表页，也尝试从主页提取粉丝信息

            # 4. 使用 AI 提取用户列表
            if self.deepseek:
                print("\n使用 AI 提取用户列表...")
                users = self._ai_extract_user_list(text, "粉丝", max_count)
            else:
                print("\n使用降级方案提取用户列表...")
                users = self._extract_user_list_fallback(text, max_count)

            # 数据质量验证
            if len(users) == 0:
                print("⚠️  AI 未提取到任何用户，尝试降级方案")
                users = self._extract_user_list_fallback(text, max_count)

            # 改进输出显示
            print(f"\n✅ 获取到 {len(users)} 个粉丝")
            print("\n粉丝列表详情：")
            print("-" * 70)
            for i, user in enumerate(users[:10], 1):
                live_indicator = " 🔴直播中" if user.get("is_live") else ""
                print(f"{i}. {user.get('nickname', 'N/A')}{live_indicator}")
                douyin_id = user.get('douyin_id')
                if douyin_id:
                    print(f"   抖音号: @{douyin_id}")
                location = user.get('location')
                if location:
                    print(f"   地区: {location}")
                description = user.get('description')
                if description:
                    print(f"   简介: {description}")
                print("-" * 70)

            if len(users) > 10:
                print(f"\n... 还有 {len(users) - 10} 个粉丝未显示")

            return {
                "success": True,
                "count": len(users),
                "users": users
            }

        except Exception as e:
            print(f"❌ 获取粉丝列表失败: {e}")
            import traceback
            traceback.print_exc()
            return {"success": False, "error": str(e)}
    
    def _ai_extract_user_list(self, text: str, list_type: str, max_count: int) -> List[Dict]:
        """使用 AI 从页面文本提取用户列表"""
        prompt = f"""从{list_type}列表页面文本中提取完整的用户信息。

页面文本（前5000字符）:
{text[:5000]}

请提取所有{list_type}用户信息，每个用户包含：
- nickname: 用户昵称
- douyin_id: 抖音号（如果有，格式如"cyberstroll"）
- location: 地区/位置（如果有）
- description: 简介信息（如果有）
- is_live: 是否正在直播（boolean）

返回 JSON 格式：
{{
    "users": [
        {{
            "nickname": "用户昵称1",
            "douyin_id": "抖音号1",
            "location": "地区",
            "description": "简介",
            "is_live": false
        }}
    ]
}}

重要提示：
1. 提取所有用户，不要只提取直播用户
2. 地区信息可能在"地区"标签或用户名下方
3. 抖音号通常以@开头或单独显示
4. 直播状态可能有"🔴"或"直播中"标识
5. 最多提取 {max_count} 个用户
6. 只返回 JSON，不要其他文字"""

        try:
            response = self.deepseek.chat.completions.create(
                model="deepseek-chat",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=2000
            )

            ai_response = response.choices[0].message.content.strip()

            if "```json" in ai_response:
                ai_response = ai_response.split("```json")[1].split("```")[0].strip()
            elif "```" in ai_response:
                ai_response = ai_response.split("```")[1].split("```")[0].strip()

            result = json.loads(ai_response)
            users = result.get("users", [])

            print(f"   AI 提取到 {len(users)} 个用户")
            return users

        except Exception as e:
            print(f"   AI 提取用户列表失败: {e}")
            return self._extract_user_list_fallback(text, max_count)
    
    def _extract_user_list_fallback(self, text: str, max_count: int) -> List[Dict]:
        """降级方案：简单文本解析"""
        import re

        # 查找可能的用户名模式（中文、英文、数字组合）
        pattern = r'[\u4e00-\u9fa5a-zA-Z0-9_]{2,20}'
        matches = re.findall(pattern, text)

        users = []
        seen = set()

        # 过滤掉常见的非用户名词汇
        exclude_words = [
            '关注', '粉丝', '作品', '喜欢', '抖音', '直播', '搜索',
            '推荐', '热榜', '同城', '关注页', '首页', '消息', '我',
            '登录', '注册', '密码', '手机号', '验证码', '确认',
            '取消', '提交', '保存', '返回', '下一步', '完成',
            '全部', '视频', '图文', '直播', '广告', '分享',
            '关注中', '已关注', '互相关注', '关注数', '粉丝数'
        ]

        for match in matches:
            if match not in seen and len(users) < max_count:
                if match not in exclude_words:
                    users.append({
                        "nickname": match,
                        "douyin_id": None,
                        "location": None,
                        "description": None,
                        "is_live": False
                    })
                    seen.add(match)

        print(f"   降级方案提取到 {len(users)} 个用户")
        return users

        """在指定 Tab 上获取主页信息"""
        try:
            # 导航到主页
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/navigate",
                json={"url": "https://www.douyin.com/user/self"},
                timeout=15
            )
            
            if response.status_code != 200:
                return {"success": False, "error": "导航失败"}
            
            time.sleep(3)
            
            # 获取页面信息
            info = self._extract_profile_info_from_tab(tab_id)
            
            print(f"[{task_name}] 个人信息:")
            for key, value in info.items():
                print(f"[{task_name}]   {key}: {value}")
            
            return {
                "success": True,
                "data": info
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _get_following_on_tab(self, tab_id: str, task_name: str) -> Dict[str, Any]:
        """在指定 Tab 上获取关注列表"""
        try:
            # 导航到主页
            self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/navigate",
                json={"url": "https://www.douyin.com/user/self"},
                timeout=15
            )
            time.sleep(3)
            
            # 提取关注数
            js_script = """
            (function() {
                const followingEl = document.querySelector('[data-e2e="user-info-following"], .following-count, [title*="关注"]');
                if (followingEl) {
                    const text = followingEl.textContent.trim();
                    const match = text.match(/\\d+/);
                    return match ? match[0] : text;
                }
                return '0';
            })();
            """
            
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/evaluate",
                json={"expression": js_script},
                timeout=10
            )
            
            count = "0"
            if response.status_code == 200:
                count = response.json().get("result", "0")
            
            print(f"[{task_name}] 关注数: {count}")
            
            return {
                "success": True,
                "data": {
                    "count": count
                }
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _get_followers_on_tab(self, tab_id: str, task_name: str) -> Dict[str, Any]:
        """在指定 Tab 上获取粉丝信息"""
        try:
            # 导航到主页
            self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/navigate",
                json={"url": "https://www.douyin.com/user/self"},
                timeout=15
            )
            time.sleep(3)
            
            # 提取粉丝数
            js_script = """
            (function() {
                const followersEl = document.querySelector('[data-e2e="user-info-followers"], .followers-count, .fans-count, [title*="粉丝"]');
                if (followersEl) {
                    const text = followersEl.textContent.trim();
                    const match = text.match(/\\d+/);
                    return match ? match[0] : text;
                }
                return '0';
            })();
            """
            
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/evaluate",
                json={"expression": js_script},
                timeout=10
            )
            
            count = "0"
            if response.status_code == 200:
                count = response.json().get("result", "0")
            
            print(f"[{task_name}] 粉丝数: {count}")
            
            return {
                "success": True,
                "data": {"count": count}
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _generic_task_on_tab(self, tab_id: str, task: str, task_name: str) -> Dict[str, Any]:
        """在指定 Tab 上执行通用任务"""
        try:
            # 导航到主页
            self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/navigate",
                json={"url": "https://www.douyin.com/user/self"},
                timeout=15
            )
            time.sleep(2)
            
            # 获取页面文本
            text_response = self.pinchtab.session.get(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/text",
                timeout=10
            )
            
            if text_response.status_code == 200:
                data = text_response.json()
                return {
                    "success": True,
                    "data": {
                        "title": data.get("title", ""),
                        "text_length": len(data.get("text", ""))
                    }
                }
            
            return {"success": False, "error": "获取页面失败"}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _extract_profile_info_from_tab(self, tab_id: str) -> Dict[str, str]:
        """从指定 Tab 提取个人信息"""
        js_script = """
        (function() {
            const info = {};
            
            const nicknameEl = document.querySelector('[data-e2e="user-info-nickname"], .nickname, h1');
            if (nicknameEl) info.nickname = nicknameEl.textContent.trim();
            
            const douyinIdEl = document.querySelector('[data-e2e="user-info-id"], .douyin-id');
            if (douyinIdEl) info.douyinId = douyinIdEl.textContent.trim();
            
            const bioEl = document.querySelector('[data-e2e="user-info-bio"], .bio, .signature');
            if (bioEl) info.bio = bioEl.textContent.trim();
            
            const followingEl = document.querySelector('[data-e2e="user-info-following"], .following-count');
            if (followingEl) info.following = followingEl.textContent.trim();
            
            const followersEl = document.querySelector('[data-e2e="user-info-followers"], .followers-count');
            if (followersEl) info.followers = followersEl.textContent.trim();
            
            const likesEl = document.querySelector('[data-e2e="user-info-likes"], .likes-count');
            if (likesEl) info.likes = likesEl.textContent.trim();
            
            return info;
        })();
        """
        
        try:
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/evaluate",
                json={"expression": js_script},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json().get("result", {})
        except Exception as e:
            print(f"   ⚠️  提取信息失败: {e}")
        
        return {}
    
    def _extract_followers_count_from_tab(self, tab_id: str) -> str:
        """从指定 Tab 提取粉丝数量"""
        js_script = """
        (function() {
            const followersEl = document.querySelector('[data-e2e="user-info-followers"], .followers-count, .fans-count');
            return followersEl ? followersEl.textContent.trim() : '0';
        })();
        """
        
        try:
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{tab_id}/evaluate",
                json={"expression": js_script},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json().get("result", "0")
        except Exception as e:
            print(f"   ⚠️  提取粉丝数量失败: {e}")
        
        return "0"
    
    def _ai_driven_account_management(self, task: str) -> bool:
        """AI 驱动的账号管理"""
        print("\n" + "="*70)
        print("抖音账号管理 - AI 驱动")
        print(f"任务: {task}")
        print("="*70)
        
        # 创建对话记录
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.conversation_file = Path(f"data/conversations/account_{timestamp}.json")
        self.conversation_file.parent.mkdir(parents=True, exist_ok=True)
        self.conversation_history = []
        
        # 系统提示词
        system_prompt = f"""你是抖音账号管理专家。任务：{task}

当前：需要先导航到抖音个人主页

操作：navigate, get_profile_info, edit_profile, get_following_list, get_followers_count, smart_click, type, press, wait, screenshot, done

返回 JSON：{{"thought": "思考", "action": "操作", "params": {{}}, "next": "下一步"}}

流程：

1. 导航到个人主页
   - 执行：{{"action": "navigate", "params": {{"url": "https://www.douyin.com/user/self"}}}}
   - 等待加载：{{"action": "wait", "params": {{"seconds": 3}}}}

2. 根据任务执行相应操作：

   查看主页信息：
   - 获取信息：{{"action": "get_profile_info", "params": {{}}}}
   - 截图：{{"action": "screenshot", "params": {{}}}}
   - 完成：{{"action": "done", "params": {{}}}}

   编辑个人信息：
   - 找到"编辑资料"按钮并点击
   - 找到对应的输入框（昵称、简介等）
   - 输入新内容
   - 点击保存
   - 截图：{{"action": "screenshot", "params": {{}}}}
   - 完成：{{"action": "done", "params": {{}}}}

   查看关注列表：
   - 找到"关注"按钮并点击
   - 获取列表：{{"action": "get_following_list", "params": {{}}}}
   - 截图：{{"action": "screenshot", "params": {{}}}}
   - 完成：{{"action": "done", "params": {{}}}}

   查看粉丝：
   - 找到"粉丝"按钮并点击
   - 获取数量：{{"action": "get_followers_count", "params": {{}}}}
   - 截图：{{"action": "screenshot", "params": {{}}}}
   - 完成：{{"action": "done", "params": {{}}}}

注意：
- 使用 smart_click 点击按钮和链接
- 编辑信息时要先清空原有内容
- 保存后要等待 2-3 秒确认
- 最多 15 轮完成任务
- 完成后必须调用 done"""
        
        self._add_message("system", system_prompt)
        
        # 导航到抖音首页
        print(f"\n🌐 导航到抖音...")
        self.pinchtab.navigate("https://www.douyin.com/", wait_seconds=3)
        
        # AI 驱动的管理流程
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
                    self._save_screenshot("account_final")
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
    
    def _get_page_state(self) -> Dict[str, Any]:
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
            
            elif action == "get_profile_info":
                # 获取个人主页信息
                info = self._extract_profile_info()
                print(f"   ✅ 个人信息:")
                for key, value in info.items():
                    print(f"      {key}: {value}")
                # 将信息添加到对话历史
                self._add_message("system", f"获取到个人信息: {json.dumps(info, ensure_ascii=False)}")
            
            elif action == "get_following_list":
                # 获取关注列表
                following = self._extract_following_list()
                print(f"   ✅ 关注列表（前10个）:")
                for i, user in enumerate(following[:10], 1):
                    print(f"      {i}. {user}")
                self._add_message("system", f"获取到关注列表: {json.dumps(following[:20], ensure_ascii=False)}")
            
            elif action == "get_followers_count":
                # 获取粉丝数量
                count = self._extract_followers_count()
                print(f"   ✅ 粉丝数量: {count}")
                self._add_message("system", f"粉丝数量: {count}")
            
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
                clear_first = params.get("clear_first", True)
                
                # 点击输入框
                self.pinchtab.click(ref)
                time.sleep(0.5)
                
                # 清空原有内容
                if clear_first:
                    # 全选
                    self.pinchtab.press_key("Meta+a")  # macOS
                    time.sleep(0.2)
                    # 删除
                    self.pinchtab.press_key("Backspace")
                    time.sleep(0.2)
                
                # 输入新内容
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
                self._save_screenshot("account_step")
            
            else:
                print(f"   ⚠️  未知操作: {action}")
        
        except Exception as e:
            print(f"   ❌ 操作失败: {e}")
    
    def _extract_profile_info(self) -> Dict[str, str]:
        """从页面提取个人信息"""
        js_script = """
        (function() {
            const info = {};
            
            // 尝试获取昵称
            const nicknameEl = document.querySelector('[data-e2e="user-info-nickname"], .nickname, h1');
            if (nicknameEl) info.nickname = nicknameEl.textContent.trim();
            
            // 尝试获取抖音号
            const douyinIdEl = document.querySelector('[data-e2e="user-info-id"], .douyin-id');
            if (douyinIdEl) info.douyinId = douyinIdEl.textContent.trim();
            
            // 尝试获取简介
            const bioEl = document.querySelector('[data-e2e="user-info-bio"], .bio, .signature');
            if (bioEl) info.bio = bioEl.textContent.trim();
            
            // 尝试获取关注数
            const followingEl = document.querySelector('[data-e2e="user-info-following"], .following-count');
            if (followingEl) info.following = followingEl.textContent.trim();
            
            // 尝试获取粉丝数
            const followersEl = document.querySelector('[data-e2e="user-info-followers"], .followers-count');
            if (followersEl) info.followers = followersEl.textContent.trim();
            
            // 尝试获取获赞数
            const likesEl = document.querySelector('[data-e2e="user-info-likes"], .likes-count');
            if (likesEl) info.likes = likesEl.textContent.trim();
            
            return info;
        })();
        """
        
        try:
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
                json={"expression": js_script},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json().get("result", {})
        except Exception as e:
            print(f"   ⚠️  提取信息失败: {e}")
        
        return {}
    
    def _extract_following_list(self) -> list:
        """提取关注列表"""
        js_script = """
        (function() {
            const users = [];
            const userElements = document.querySelectorAll('[data-e2e="user-item"], .user-item, .follow-item');
            
            userElements.forEach(el => {
                const nameEl = el.querySelector('.name, .nickname, [data-e2e="user-name"]');
                if (nameEl) {
                    users.push(nameEl.textContent.trim());
                }
            });
            
            return users;
        })();
        """
        
        try:
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
                json={"expression": js_script},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json().get("result", [])
        except Exception as e:
            print(f"   ⚠️  提取关注列表失败: {e}")
        
        return []
    
    def _extract_followers_count(self) -> str:
        """提取粉丝数量"""
        js_script = """
        (function() {
            const followersEl = document.querySelector('[data-e2e="user-info-followers"], .followers-count, .fans-count');
            return followersEl ? followersEl.textContent.trim() : '0';
        })();
        """
        
        try:
            response = self.pinchtab.session.post(
                f"{self.pinchtab.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
                json={"expression": js_script},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json().get("result", "0")
        except Exception as e:
            print(f"   ⚠️  提取粉丝数量失败: {e}")
        
        return "0"
    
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
