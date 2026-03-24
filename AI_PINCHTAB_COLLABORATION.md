# AI与PinchTab高效协作改进方案

## 当前问题

### 1. 状态获取低效
- 每次决策都获取完整DOM树
- 没有缓存机制
- 重复获取相同信息

### 2. 信息传递冗余
- AI接收大量不必要的数据
- 没有按需获取机制

### 3. 执行反馈延迟
- 固定等待时间,浪费资源
- 没有实时页面变化检测

### 4. 单向协作
- AI只能主动查询,无法接收事件
- PinchTab无法主动通知AI

## 改进方案

### 方案1: 智能状态缓存

```python
class PinchTabClient:
    def __init__(self):
        self._snapshot_cache = {
            'data': None,
            'hash': None,
            'timestamp': 0
        }

    def get_snapshot(self, force_refresh=False):
        """智能获取snapshot,避免重复获取"""

        # 计算页面哈希(轻量级)
        current_hash = self._get_page_hash()

        # 如果页面未变化且缓存有效,返回缓存
        if not force_refresh and current_hash == self._snapshot_cache['hash']:
            return self._snapshot_cache['data']

        # 获取完整snapshot
        snapshot = self._fetch_full_snapshot()

        # 更新缓存
        self._snapshot_cache = {
            'data': snapshot,
            'hash': current_hash,
            'timestamp': time.time()
        }

        return snapshot

    def _get_page_hash(self) -> str:
        """轻量级页面哈希计算"""
        # 只获取关键信息计算哈希
        response = self.session.post(
            f"{self.base_url}/tabs/{self.tab_id}/evaluate",
            json={"expression": """
                (function() {
                    return {
                        url: window.location.href,
                        title: document.title,
                        bodyHash: document.body.textContent.length,
                        nodeCount: document.querySelectorAll('*').length
                    };
                })();
            """},
            timeout=5
        )
        # 简化:返回URL作为标识
        return response.json().get('result', {}).get('value', {}).get('url', '')
```

### 方案2: 按需信息提取

```python
class SmartActionExecutor:
    """智能执行器 - 按需获取信息"""

    def get_page_state_for_ai(self, ai_context: Dict) -> Dict[str, Any]:
        """
        根据AI上下文,只返回必要的信息

        ai_context: {
            'last_action': 'click',
            'current_goal': 'navigate_to_follow',
            'needs': ['url', 'button_refs']  # AI明确需要的信息
        }
        """

        result = {}

        # 根据AI需求,按需获取信息
        if 'url' in ai_context.get('needs', []):
            result['url'] = self._get_url_fast()

        if 'button_refs' in ai_context.get('needs', []):
            result['button_refs'] = self._get_buttons_only()

        if 'text_summary' in ai_context.get('needs', []):
            result['text_summary'] = self._get_text_summary()

        # 默认返回基础状态
        result['timestamp'] = time.time()
        result['page_hash'] = self._get_page_hash()

        return result

    def _get_buttons_only(self) -> List[Dict]:
        """只获取按钮元素,不是整个DOM"""
        snapshot = self.pinchtab.get_snapshot()
        return [
            node for node in snapshot.get('nodes', [])
            if node.get('role') in ['button', 'link']
        ]

    def _get_text_summary(self) -> str:
        """获取文本摘要,不是全文"""
        # 使用JavaScript获取前500字符
        js_code = """
            document.body.textContent.substring(0, 500)
        """
        response = self.pinchtab.session.post(
            f"{self.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
            json={"expression": js_code},
            timeout=5
        )
        return response.json().get('result', {}).get('value', '')
```

### 方案3: 事件驱动反馈

```python
class EventDrivenPinchTabClient:
    """事件驱动的PinchTab客户端"""

    def __init__(self):
        self.event_handlers = []
        self._is_monitoring = False

    def start_monitoring(self, callback):
        """开始监听页面事件"""

        def monitor_loop():
            while self._is_monitoring:
                events = self._detect_page_events()

                if events:
                    for event in events:
                        callback(event)

                time.sleep(0.5)  # 轻量级轮询

        import threading
        self._is_monitoring = True
        self.monitor_thread = threading.Thread(target=monitor_loop)
        self.monitor_thread.start()

    def _detect_page_events(self) -> List[Dict]:
        """检测页面变化事件"""

        events = []

        # 检测URL变化
        current_url = self._get_current_url()
        if current_url != self.last_url:
            events.append({
                'type': 'url_changed',
                'from': self.last_url,
                'to': current_url
            })
            self.last_url = current_url

        # 检测新元素加载
        current_hash = self._get_page_hash()
        if current_hash != self.last_hash:
            events.append({
                'type': 'content_changed',
                'hash': current_hash
            })
            self.last_hash = current_hash

        # 检测错误(弹窗、验证码等)
        error_elements = self._check_errors()
        if error_elements:
            events.append({
                'type': 'error_detected',
                'errors': error_elements
            })

        return events

    def stop_monitoring(self):
        """停止监听"""
        self._is_monitoring = False
        if hasattr(self, 'monitor_thread'):
            self.monitor_thread.join(timeout=2)
```

### 方案4: 双向协作接口

```python
class CollaborativeAIPlanner:
    """协作式AI规划器 - 可接收PinchTab事件"""

    def __init__(self, pinchtab_client):
        self.pinchtab = pinchtab_client
        self.pending_actions = []

        # 注册事件处理
        pinchtab_client.start_monitoring(self._on_page_event)

    def _on_page_event(self, event: Dict):
        """处理PinchTab主动上报的事件"""

        if event['type'] == 'url_changed':
            print(f"📍 页面跳转: {event['from']} → {event['to']}")
            # 自动更新上下文
            self._update_context_for_url(event['to'])

        elif event['type'] == 'content_changed':
            print("🔄 页面内容变化")
            # 清除缓存,下次决策获取新数据
            self.pinchtab._snapshot_cache['hash'] = None

        elif event['type'] == 'error_detected':
            print(f"❌ 检测到错误: {event['errors']}")
            # 自动触发错误处理流程
            self._handle_error(event['errors'])

    def plan_next_action(self) -> Dict:
        """规划下一步操作 - 考虑最新事件"""

        # 检查是否有待处理的紧急事件
        urgent_events = self._get_urgent_events()
        if urgent_events:
            return self._handle_urgent_event(urgent_events[0])

        # 正常决策流程
        page_state = self.pinchtab.get_page_state_for_ai({
            'needs': ['url', 'button_refs', 'text_summary']
        })

        return self._make_decision(page_state)
```

### 方案5: 流式执行反馈

```python
class StreamingActionExecutor:
    """流式执行器 - 实时反馈执行进度"""

    def execute_with_streaming(self, action: Dict, callback):
        """执行操作并流式返回反馈"""

        action_type = action.get('action')

        # 开始执行
        callback({'type': 'start', 'action': action_type})

        if action_type == 'navigate':
            # 导航过程实时反馈
            for progress in self._navigate_with_progress(action['params']):
                callback({'type': 'progress', 'data': progress})

        elif action_type == 'extract_data':
            # 数据提取流式反馈
            for chunk in self._extract_streaming(action['params']):
                callback({'type': 'data_chunk', 'data': chunk})

        # 完成
        callback({'type': 'complete', 'result': result})

    def _navigate_with_progress(self, params):
        """导航过程实时反馈"""
        url = params['url']

        yield {'step': 'starting', 'url': url}

        self.pinchtab.navigate(url)

        yield {'step': 'navigating', 'progress': 50}

        # 实时检测URL变化
        for i in range(10):
            current_url = self._get_current_url()
            if url in current_url:
                yield {'step': 'arrived', 'url': current_url}
                break
            time.sleep(0.3)

        yield {'step': 'waiting_load', 'progress': 80}
        time.sleep(1)
        yield {'step': 'done', 'progress': 100}
```

## 实施建议

### 优先级

1. **高优先级**: 方案1(智能缓存) + 方案2(按需获取)
   - 立即减少30-50%的网络请求
   - 提升响应速度

2. **中优先级**: 方案4(双向协作)
   - 建立事件驱动机制
   - 提升智能化水平

3. **低优先级**: 方案3(事件监听) + 方案5(流式反馈)
   - 需要更多开发时间
   - 可作为长期优化

### 实施步骤

1. 先实现智能缓存,验证效果
2. 改造AIPlanner,支持按需信息获取
3. 建立事件驱动机制
4. 添加流式反馈接口
5. 性能测试和优化

## 预期效果

- **网络请求减少**: 40-60%
- **响应速度提升**: 2-3倍
- **资源占用降低**: 30-50%
- **智能化提升**: 主动响应页面变化
