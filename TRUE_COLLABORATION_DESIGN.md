# AI-PinchTab 真正的协同设计

## 核心理念

**AI 是大脑,PinchTab 是手和眼**

- 大脑不需要手一直汇报"我在动",只需要知道"我到达了"
- 眼睛应该主动报告"看到目标了",而不是等大脑问"看到了吗"
- 手应该知道"点击后需要等待页面跳转",而不是大脑强制等待3秒

## 当前问题

### 问题1: 单向信息流

```
AI: "给我看页面状态"
PinchTab: "给你完整DOM树"
AI: 分析... "点击这个"
PinchTab: "点击了"
AI: "再给我看页面状态"
PinchTab: "又给你完整DOM树"
```

**问题**: 浪带宽费、低效、重复

### 问题2: 固定等待时间

```python
# 不管什么操作都等待相同时间
result = self.executor.execute(action)
time.sleep(2)  # 盲等
new_page_state = self.executor.get_page_state()
```

**问题**: 
- navigate需要5秒,只需要1秒,但都等2秒
- 有时1秒就完成了,却等了2秒
- 有时3秒还没完成,2秒就停止等待

### 问题3: 被动检测异常

```python
# 只有AI主动查询才能发现异常
if self.ai._is_page_state_broken(new_page_state):
    print("检测到页面异常")
```

**问题**: PinchTab第一时间就知道异常,但AI要等1-2秒才发现

## 真正的协同设计

### 设计原则

1. **按需获取**: AI只告诉PinchTab"我需要什么",PinchTab只返回"你需要的数据"
2. **主动反馈**: PinchTab主动汇报"页面变化了",不需要AI反复查询
3. **智能等待**: 根据操作类型,PinchTab自己判断"等待时间够了"
4. **事件驱动**: PinchTab事件驱动AI决策,而不是AI轮询PinchTab状态

### 协同协议

#### 协议1: 感知 - 按需获取信息

**当前低效方式**:
```python
# AI获取所有信息,99%都用不到
page_state = executor.get_page_state()
# 包含: url, title, text, snapshot(完整DOM树)
```

**高效协同方式**:
```python
# AI告诉PinchTab: 我只需要这些信息
page_info = pinchtab.get_page_info(needs={
    'url': True,        # 我要URL
    'buttons': True,     # 我要按钮列表
    'text_summary': True # 我要文本摘要(前500字)
})
```

PinchTab内部实现:
```python
def get_page_info(self, needs: Dict) -> Dict:
    """按需返回页面信息"""
    result = {}

    if needs.get('url'):
        result['url'] = self._get_url_fast()

    if needs.get('buttons'):
        result['buttons'] = self._get_buttons_only()

    if needs.get('text_summary'):
        result['text_summary'] = self._get_text_summary()

    return result
```

**优势**: 
- 减少数据传输 90%
- 响应速度提升 3-5倍

#### 协议2: 执行 - 智能等待和反馈

**当前低效方式**:
```python
result = executor.execute(action)  # PinchTab只说"执行了"
time.sleep(2)  # AI盲等2秒
new_state = executor.get_page_state()  # 再问"现在怎么样了"
```

**高效协同方式**:
```python
# AI: "帮我导航到 /follow,完成后告诉我"
result = pinchtab.navigate_and_wait(
    url="https://www.douyin.com/follow",
    wait_for="url_change"  # 等待URL变化
)
# result = {'success': True, 'url': 'https://www.douyin.com/follow'}
```

PinchTab内部实现:
```python
def navigate_and_wait(self, url, wait_for="url_change", timeout=10):
    """导航并智能等待"""
    self.navigate(url)

    # 智能等待
    if wait_for == "url_change":
        # 主动检测URL变化
        for i in range(timeout * 10):  # 每0.1秒检查一次
            current_url = self._get_url_fast()
            if url in current_url:
                return {'success': True, 'url': current_url}
            time.sleep(0.1)

        return {'success': False, 'error': 'timeout'}

    elif wait_for == "element_load":
        # 等待特定元素加载
        element_selector = wait_for
        for i in range(timeout * 10):
            if self._element_exists(element_selector):
                return {'success': True}
            time.sleep(0.1)

        return {'success': False, 'error': 'element_not_found'}
```

**优势**:
- 不需要固定的2秒等待
- 实际需要多久就等多久
- 不会浪费等待时间

#### 协议3: 反馈 - 主动事件通知

**当前低效方式**:
```python
# AI每秒都问: "页面变了吗?"
for i in range(10):
    state = executor.get_page_state()
    if state['url'] == target_url:
        break
    time.sleep(1)
```

**高效协同方式**:
```python
# AI注册事件处理器
pinchtab.on_page_change(lambda event: {
    'type': 'url_changed',
    'from': event.old_url,
    'to': event.new_url
})

# PinchTab主动推送给AI
```

PinchTab内部实现:
```python
class EventDrivenPinchTab:
    def __init__(self):
        self.event_handlers = []
        self.last_url = None

    def on_page_change(self, handler):
        """注册事件处理器"""
        self.event_handlers.append(handler)

    def _monitor_page(self):
        """后台监控页面变化"""
        while self.is_monitoring:
            current_url = self._get_url_fast()

            if current_url != self.last_url:
                # 主动通知所有处理器
                event = {
                    'type': 'url_changed',
                    'old_url': self.last_url,
                    'new_url': current_url
                }
                for handler in self.event_handlers:
                    handler(event)

                self.last_url = current_url

            time.sleep(0.2)  # 每0.2秒检查一次
```

**优势**:
- AI不需要轮询
- 事件实时推送
- 响应更快

#### 协议4: 恢复 - 智能异常处理

**当前低效方式**:
```python
# AI判断页面是否异常
if not page_state['url'] or not page_state['title']:
    # AI决定刷新
    executor.execute({'action': 'refresh'})
    time.sleep(3)
    # AI再检查
```

**高效协同方式**:
```python
# PinchTab自己检测异常并自动恢复
result = pinchtab.navigate(url)

if not result['success']:
    # PinchTab自动尝试恢复
    recovery = pinchtab.auto_recover()
    # recovery = {'method': 'refresh', 'success': True}
```

PinchTab内部实现:
```python
def auto_recover(self) -> Dict:
    """自动恢复页面"""
    # 策略1: 刷新
    if self._is_page_broken():
        print("检测到页面异常,尝试刷新")
        self.refresh()
        time.sleep(2)

        if not self._is_page_broken():
            return {'method': 'refresh', 'success': True}

    # 策略2: 重新导航
    print("刷新无效,重新导航")
    self.navigate(self.last_valid_url)
    time.sleep(2)

    if not self._is_page_broken():
        return {'method': 'renavigate', 'success': True}

    # 策略3: 重建实例
    print("需要重建实例")
    self.rebuild_instance()
    return {'method': 'rebuild', 'success': True}
```

**优势**:
- PinchTab知道如何恢复,不需要AI决策
- 恢复速度更快
- AI专注于业务逻辑

## 完整的协同流程示例

### 当前低效流程

```python
# 第1轮
page_state = executor.get_page_state()  # 获取完整DOM
action = ai.plan_next_action(page_state)  # AI决策
result = executor.execute(action)  # 执行
time.sleep(2)  # 盲等
new_state = executor.get_page_state()  # 再次获取完整DOM
verification = ai.verify_action_result(action, result, new_state)  # AI验证

# 第2轮 - 重复...
```

**总耗时**: 每轮 3-5秒,90%时间在等待和传输数据

### 高效协同流程

```python
# AI初始化: 告诉PinchTab我关注什么
pinchtab.subscribe(events=['url_change', 'element_load', 'error'])

# 第1轮
# AI: "我需要知道当前URL和可用按钮"
page_info = pinchtab.get_page_info(needs={'url', 'buttons'})

# AI: "点击关注按钮,等待URL变化"
result = pinchtab.click_and_wait(
    element_ref='e13',
    wait_for='url_change',
    timeout=10
)

# PinchTab主动通知事件
# event = {'type': 'url_changed', 'to': 'https://www.douyin.com/follow'}

# AI: "我到了关注页,给我看文本摘要"
page_info = pinchtab.get_page_info(needs={'text_summary'})

# AI: "提取用户数据,等待数据加载完成"
result = pinchtab.extract_data_and_wait(
    type='user_list',
    schema={'max_count': 20},
    wait_for='data_ready'
)
```

**总耗时**: 每轮 1-2秒,时间都在执行必要操作

## 实施路线图

### 第一阶段: 按需获取 (立即实施)
- [ ] 实现 `get_page_info(needs)` 方法
- [ ] 改造 AIPlanner,明确需要哪些信息
- [ ] 减少 70% 的数据传输

### 第二阶段: 智能等待 (本周完成)
- [ ] 实现 `navigate_and_wait()` 方法
- [ ] 实现 `click_and_wait()` 方法
- [ ] 实现 `extract_data_and_wait()` 方法
- [ ] 减少 50% 的等待时间

### 第三阶段: 事件驱动 (下周完成)
- [ ] 实现 `on_page_change()` 监听
- [ ] 实现 `on_error()` 监听
- [ ] 改造 TaskOrchestrator,基于事件驱动
- [ ] 提升 2-3倍响应速度

### 第四阶段: 智能恢复 (下周完成)
- [ ] 实现 `auto_recover()` 方法
- [ ] PinchTab自动检测异常
- [ ] PinchTab自动执行恢复策略

## 预期效果

- **数据传输减少**: 70-90%
- **响应速度提升**: 2-5倍
- **错误恢复速度**: 提升3倍
- **整体任务耗时**: 减少 40-60%

## 关键指标

### 当前性能
- 每轮决策耗时: 3-5秒
- 数据传输量: 每次完整DOM (~500KB)
- 异常检测延迟: 1-2秒
- 总任务耗时: 20-30秒

### 目标性能
- 每轮决策耗时: 1-2秒
- 数据传输量: 按需数据 (~50KB)
- 异常检测延迟: <0.5秒
- 总任务耗时: 8-12秒
