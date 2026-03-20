# 设计文档：系统集成和端到端验证

## 1. 架构决策

### 1.1 核心决策：完全使用 PinchTab HTTP API

**问题：** 原系统存在 API 不一致问题
- PinchTabClient 声称使用 HTTP API，但实际调用混合了 Selenium 方法
- SessionManager 和 TaskExecutor 使用了不存在的构造函数参数
- 代码处于半重构状态，无法正常运行

**决策：** 完全重构为纯 PinchTab HTTP API
- 移除所有 Selenium 依赖
- 使用 PinchTab 的 Accessibility Tree 和 element refs (e0, e1, e2...)
- 统一所有模块的 API 调用方式

**理由：**
1. PinchTab 是独立的 HTTP 服务，更适合 AI 代理控制
2. Accessibility Tree 比 CSS 选择器更稳定可靠
3. Token 效率更高（800 tokens/page vs 10,000+）
4. 支持多实例和持久会话

### 1.2 PinchTab API 架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Python 应用层                             │
│  - DeepSeekBrain (AI 大脑)                                   │
│  - TaskExecutor (任务执行器)                                 │
│  - SessionManager (会话管理器)                               │
│  - DouyinPublisher (业务逻辑)                                │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP API
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              PinchTabClient (HTTP 客户端)                    │
│  - navigate(), click(), fill(), press()                     │
│  - get_snapshot(), get_text(), find_elements()              │
│  - evaluate(), screenshot()                                 │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP Requests
                     ▼
┌─────────────────────────────────────────────────────────────┐
│           PinchTab Server (localhost:9867)                  │
│  - /instances/launch - 创建浏览器实例                        │
│  - /instances/{id}/tabs/open - 打开标签页                   │
│  - /tabs/{id}/action - 执行操作                             │
│  - /tabs/{id}/snapshot - 获取页面结构                       │
│  - /tabs/{id}/text - 提取文本                               │
│  - /tabs/{id}/find - 查找元素                               │
└────────────────────┬────────────────────────────────────────┘
                     │ Chrome DevTools Protocol
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                  Chrome 浏览器                               │
└─────────────────────────────────────────────────────────────┘
```

## 2. 组件设计

### 2.1 PinchTabClient 重构

**新接口设计：**

```python
class PinchTabClient:
    def __init__(self, base_url=None, timeout=30, auto_start=True, mode="headed"):
        """
        mode: "headed" (有界面) 或 "headless" (无界面)
        auto_start: 自动启动 PinchTab 服务
        """
        self.instance_id = None  # 浏览器实例 ID
        self.tab_id = None       # 标签页 ID
    
    # 核心方法
    def navigate(self, url: str) -> Dict
    def get_snapshot(self, filter_type="interactive") -> Dict
    def click(self, ref: str) -> bool  # 使用 element ref
    def fill(self, ref: str, text: str) -> bool
    def press(self, ref: str, key: str) -> bool
    def scroll(self, direction: str, amount: int) -> bool
    def get_text(self, mode="readable") -> str
    def find_elements(self, text=None, selector=None) -> List[Dict]
    def evaluate(self, script: str) -> Dict
    def screenshot(self, quality=80) -> bytes
```

**关键变化：**
1. 不再使用 CSS 选择器，改用 element refs (e0, e1...)
2. 添加 `get_snapshot()` 获取 Accessibility Tree
3. 添加 `find_elements()` 查找元素
4. 移除 Selenium 特定方法（如 `wait_for_element` 返回元素对象）

### 2.2 TaskExecutor 适配

**操作类型映射：**

| 操作类型 | 参数 | PinchTab API |
|---------|------|--------------|
| navigate | url | POST /tabs/{id}/action {"kind":"navigate"} |
| click | ref | POST /tabs/{id}/action {"kind":"click", "ref":"e5"} |
| fill | ref, value | POST /tabs/{id}/action {"kind":"fill", "ref":"e3", "value":"text"} |
| press | ref, key | POST /tabs/{id}/action {"kind":"press", "ref":"e7", "key":"Enter"} |
| scroll | direction, amount | POST /tabs/{id}/action {"kind":"scroll"} |
| snapshot | filter | GET /tabs/{id}/snapshot?filter=interactive |
| find | text/selector | GET /tabs/{id}/find?text=搜索 |

**智能元素查找：**
```python
# 如果 AI 没有提供 ref，自动查找
if not ref and text:
    elements = self.browser.find_elements(text=text)
    if elements:
        ref = elements[0].get("ref")
```

### 2.3 DeepSeekBrain 提示词更新

**新提示词强调：**
1. 使用 element refs 而不是 CSS 选择器
2. 从 snapshot 中获取可用的 refs
3. 使用 find 操作查找元素
4. 使用 snapshot 操作获取页面结构

**示例计划：**
```json
{
    "action": "click",
    "params": {"ref": "e5"},
    "reason": "点击搜索按钮",
    "expected_result": "打开搜索结果页"
}
```

### 2.4 SessionManager 简化

**移除的参数：**
- `headless` - 改用 `mode` 参数
- `user_data_dir` - PinchTab 自动管理

**新接口：**
```python
SessionManager(platform="douyin", mode="headed")
```

## 3. 系统启动流程

### 3.1 自动启动序列

```
1. 创建 PinchTabClient
   ├─ 检查服务是否运行 (GET /health)
   ├─ 如果未运行，启动服务 (pinchtab server)
   ├─ 等待服务就绪
   ├─ 创建浏览器实例 (POST /instances/launch)
   └─ 创建标签页 (POST /instances/{id}/tabs/open)

2. 初始化 DeepSeekBrain
   └─ 测试 API 连接

3. 验证协作
   ├─ 浏览器导航到测试页面
   ├─ 获取页面快照
   ├─ AI 分析页面
   ├─ AI 制定计划
   └─ 确认协作正常
```

### 3.2 SystemBootstrap 实现

```python
class SystemBootstrap:
    def bootstrap(self) -> bool:
        # 步骤 1: 确保组件可用
        if not self._ensure_components_available():
            return False
        
        # 步骤 2: 验证协作
        if not self._verify_collaboration():
            return False
        
        return True
```

## 4. 测试策略

### 4.1 集成测试

**测试脚本：** `test_pinchtab_integration.py`

**测试用例：**
1. PinchTab 客户端基本功能
   - 创建客户端
   - 导航页面
   - 获取快照
   - 查找元素
   - 提取文本

2. SessionManager 集成
   - 创建会话管理器
   - 加载已保存会话
   - 验证 API 兼容性

3. AI-浏览器协作
   - AI 分析页面
   - AI 制定计划
   - 浏览器执行操作

4. SystemBootstrap 完整流程
   - 自动启动服务
   - 初始化组件
   - 验证协作

### 4.2 验收标准

每个测试必须：
- ✅ 无异常抛出
- ✅ 返回预期结果
- ✅ 正确清理资源

## 5. 数据流设计

### 5.1 页面信息流

```
浏览器页面
    ↓ GET /tabs/{id}/snapshot
Accessibility Tree (JSON)
    ↓ 传递给 AI
AI 分析
    ↓ 返回计划
{
    "action": "click",
    "params": {"ref": "e5"}
}
    ↓ 执行
POST /tabs/{id}/action
    ↓ 返回结果
{"success": true}
    ↓ 传递给 AI
AI 评估
    ↓ 决定下一步
继续/修正/完成
```

### 5.2 会话持久化

```
用户登录
    ↓ 执行 JavaScript
获取 document.cookie
    ↓ 保存
{
    "platform": "douyin",
    "cookies": [...],
    "url": "https://creator.douyin.com/",
    "timestamp": 1234567890
}
    ↓ 下次启动
加载 cookies
    ↓ 执行 JavaScript
document.cookie = "..."
    ↓ 刷新页面
恢复登录状态
```

## 6. 错误处理

### 6.1 服务启动失败

```python
try:
    client = PinchTabClient(auto_start=True)
except RuntimeError as e:
    if "pinchtab 命令未找到" in str(e):
        print("请安装 PinchTab:")
        print("curl -fsSL https://pinchtab.com/install.sh | bash")
    elif "服务启动失败" in str(e):
        print("请检查端口 9867 是否被占用")
```

### 6.2 API 调用失败

```python
try:
    result = client.navigate(url)
    if not result.get("success"):
        # 重试或报告错误
except requests.exceptions.Timeout:
    # 超时处理
except requests.exceptions.ConnectionError:
    # 连接错误处理
```

### 6.3 元素未找到

```python
# AI 计划中没有 ref，尝试查找
if not ref:
    elements = browser.find_elements(text=hint_text)
    if not elements:
        return {"status": "failed", "message": "未找到元素"}
    ref = elements[0].get("ref")
```

## 7. 性能优化

### 7.1 Token 效率

- 使用 `filter="interactive"` 只获取可交互元素
- 使用 `mode="readable"` 获取清理后的文本
- 避免传递完整 HTML 给 AI

### 7.2 响应速度

- 复用浏览器实例和标签页
- 使用持久会话避免重复登录
- 并行执行独立操作

## 8. 安全考虑

### 8.1 本地服务

- PinchTab 默认绑定 127.0.0.1
- 只接受本地连接
- 可选设置 PINCHTAB_TOKEN 认证

### 8.2 会话安全

- Cookie 保存在本地文件
- 7天过期机制
- 不传输敏感信息到外部

## 9. 扩展性

### 9.1 多平台支持

```python
login_urls = {
    "douyin": "https://creator.douyin.com/",
    "github": "https://github.com/login",
    "youtube": "https://studio.youtube.com/",
    # 易于添加新平台
}
```

### 9.2 多实例支持

```python
# 可以创建多个独立的浏览器实例
client1 = PinchTabClient()  # 实例 1
client2 = PinchTabClient()  # 实例 2
```

## 10. 文档更新

需要更新的文档：
- ✅ `SYSTEM_DESIGN.md` - 反映新架构
- ✅ `START_PINCHTAB.md` - 更新启动说明
- ✅ `README.md` - 更新安装和使用指南
- ✅ 示例代码 - 更新 API 调用

## 11. 迁移指南

### 11.1 从 Selenium 迁移

**旧代码：**
```python
element = browser.find_element(By.CSS_SELECTOR, "#search")
element.send_keys("text")
element.submit()
```

**新代码：**
```python
# 获取快照找到元素
snapshot = browser.get_snapshot()
# 或直接查找
elements = browser.find_elements(text="搜索")
ref = elements[0]["ref"]
# 填充和提交
browser.fill(ref, "text")
browser.press(ref, "Enter")
```

### 11.2 API 对照表

| Selenium | PinchTab |
|----------|----------|
| driver.get(url) | client.navigate(url) |
| driver.find_element() | client.find_elements() |
| element.click() | client.click(ref) |
| element.send_keys() | client.fill(ref, text) |
| driver.execute_script() | client.evaluate(script) |
| driver.get_screenshot_as_png() | client.screenshot() |

## 12. 总结

重构完成后的系统：
- ✅ 完全基于 PinchTab HTTP API
- ✅ 使用 Accessibility Tree 和 element refs
- ✅ 统一的 API 接口
- ✅ 自动服务管理
- ✅ 完整的错误处理
- ✅ 全面的集成测试

系统现在可以正常运行，准备进行端到端验证。
