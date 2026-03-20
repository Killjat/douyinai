# PinchTab 网页操作能力全景图

**研究时间：** 2026-03-19  
**研究目标：** 全面了解 PinchTab 在网页上的所有操作能力

---

## 1. 核心操作能力

### 1.1 导航操作

| 操作 | CLI 命令 | HTTP API | 说明 |
|------|----------|----------|------|
| 导航到 URL | `pinchtab nav <url>` | `POST /tabs/{tabId}/navigate` | 跳转到指定页面 |
| 刷新页面 | - | `POST /tabs/{tabId}/navigate` (same URL) | 重新加载当前页面 |
| 后退 | - | `POST /tabs/{tabId}/action` (kind: back) | 浏览器后退 |
| 前进 | - | `POST /tabs/{tabId}/action` (kind: forward) | 浏览器前进 |

### 1.2 元素交互

| 操作 | CLI 命令 | HTTP API | 说明 |
|------|----------|----------|------|
| 点击 | `pinchtab click <ref>` | `POST /tabs/{tabId}/action` (kind: click) | 点击元素 |
| 输入文本 | `pinchtab type <ref> <text>` | `POST /tabs/{tabId}/action` (kind: type) | 输入文本到元素 |
| 填充 | `pinchtab fill <ref> <text>` | `POST /tabs/{tabId}/action` (kind: fill) | 直接设置值 |
| 按键 | `pinchtab press <key>` | `POST /tabs/{tabId}/action` (kind: press) | 按下键盘键 |
| 悬停 | `pinchtab hover <ref>` | `POST /tabs/{tabId}/action` (kind: hover) | 鼠标悬停 |
| 选择 | `pinchtab select <ref> <value>` | `POST /tabs/{tabId}/action` (kind: select) | 下拉框选择 |
| 聚焦 | - | `POST /tabs/{tabId}/action` (kind: focus) | 聚焦元素 |

### 1.3 滚动操作

| 操作 | CLI 命令 | HTTP API | 说明 |
|------|----------|----------|------|
| 滚动到元素 | `pinchtab scroll <ref>` | `POST /tabs/{tabId}/action` (kind: scroll) | 滚动到可见 |
| 滚动像素 | `pinchtab scroll --pixels <n>` | `POST /tabs/{tabId}/action` (kind: scroll) | 滚动指定距离 |
| 滚动到顶部 | - | JavaScript: `window.scrollTo(0, 0)` | 通过 eval 实现 |
| 滚动到底部 | - | JavaScript: `window.scrollTo(0, document.body.scrollHeight)` | 通过 eval 实现 |

### 1.4 文件操作

| 操作 | CLI 命令 | HTTP API | 说明 |
|------|----------|----------|------|
| 上传文件 | `pinchtab upload <path>` | `POST /tabs/{tabId}/upload` | 设置文件输入 |
| 下载文件 | `pinchtab download <url>` | `POST /tabs/{tabId}/download` | 下载文件 |

---

## 2. 信息提取能力

### 2.1 页面内容

| 操作 | CLI 命令 | HTTP API | 返回格式 |
|------|----------|----------|----------|
| 提取文本 | `pinchtab text` | `GET /tabs/{tabId}/text` | 纯文本 |
| Readable 模式 | `pinchtab text --mode readable` | `GET /tabs/{tabId}/text?mode=readable` | 去除导航/广告 |
| Raw 模式 | `pinchtab text --mode raw` | `GET /tabs/{tabId}/text?mode=raw` | 完整文本 |
| 可访问性树 | `pinchtab snap` | `GET /tabs/{tabId}/snapshot` | JSON 结构 |
| 查找元素 | `pinchtab find <query>` | `GET /tabs/{tabId}/find?q=<query>` | 元素列表 |

### 2.2 视觉输出

| 操作 | CLI 命令 | HTTP API | 格式 |
|------|----------|----------|------|
| 截图 | `pinchtab screenshot` | `GET /tabs/{tabId}/screenshot` | JPEG (base64) |
| 导出 PDF | `pinchtab pdf` | `GET /tabs/{tabId}/pdf` | PDF 文件 |

### 2.3 页面状态

| 操作 | CLI 命令 | HTTP API | 说明 |
|------|----------|----------|------|
| 获取 URL | - | `GET /tabs/{tabId}/text` (url 字段) | 当前页面 URL |
| 获取标题 | - | `GET /tabs/{tabId}/text` (title 字段) | 页面标题 |
| 获取 Cookie | - | `GET /tabs/{tabId}/cookies` | Cookie 列表 |

---

## 3. JavaScript 执行能力

### 3.1 Eval 操作

| 操作 | CLI 命令 | HTTP API | 说明 |
|------|----------|----------|------|
| 执行 JS | `pinchtab eval <script>` | `POST /tabs/{tabId}/action` (kind: evaluate) | 运行任意 JS |
| 获取返回值 | - | 响应中的 `result` 字段 | JS 执行结果 |

### 3.2 常用 JavaScript 场景

```javascript
// 1. 获取元素属性
document.querySelector('#id').getAttribute('data-value')

// 2. 修改元素样式
document.querySelector('#id').style.display = 'none'

// 3. 触发事件
document.querySelector('#id').dispatchEvent(new Event('change'))

// 4. 获取表单数据
Array.from(document.querySelectorAll('input')).map(i => ({
    name: i.name,
    value: i.value
}))

// 5. 等待元素出现
await new Promise(resolve => {
    const check = () => {
        if (document.querySelector('#target')) resolve();
        else setTimeout(check, 100);
    };
    check();
})

// 6. 模拟拖放
const dataTransfer = new DataTransfer();
// ... (虽然文件上传受限)
```

---

## 4. 会话管理能力

### 4.1 Cookie 管理

| 操作 | HTTP API | 说明 |
|------|----------|------|
| 获取 Cookie | `GET /tabs/{tabId}/cookies` | 读取所有 Cookie |
| 设置 Cookie | `POST /tabs/{tabId}/cookies` | 批量注入 Cookie |
| 删除 Cookie | - | 通过 JavaScript 实现 |

### 4.2 存储管理

```javascript
// LocalStorage
localStorage.setItem('key', 'value')
localStorage.getItem('key')

// SessionStorage
sessionStorage.setItem('key', 'value')

// IndexedDB
// 通过 JavaScript 完整访问
```

### 4.3 Profile 管理

| 操作 | CLI 命令 | 说明 |
|------|----------|------|
| 列出 Profile | `pinchtab profiles` | 查看所有配置文件 |
| 创建实例 | `pinchtab instance launch --profile <name>` | 使用指定 Profile |
| 持久化会话 | 自动 | Cookie 和状态自动保存 |

---

## 5. 多标签页管理

### 5.1 标签页操作

| 操作 | CLI 命令 | HTTP API | 说明 |
|------|----------|----------|------|
| 列出标签页 | `pinchtab tab list` | `GET /instances/{id}/tabs` | 所有标签页 |
| 打开标签页 | `pinchtab tab open <url>` | `POST /instances/{id}/tabs/open` | 新建标签页 |
| 关闭标签页 | `pinchtab tab close <id>` | `POST /tabs/{id}/close` | 关闭指定标签页 |
| 切换标签页 | - | 通过不同的 tabId 调用 API | 操作不同标签页 |

### 5.2 多标签页场景

```python
# 场景 1: 并行处理多个页面
tabs = [
    create_tab("https://page1.com"),
    create_tab("https://page2.com"),
    create_tab("https://page3.com")
]

for tab in tabs:
    process_page(tab)

# 场景 2: 主从页面协作
main_tab = create_tab("https://main.com")
helper_tab = create_tab("https://helper.com")

# 从 helper 获取数据
data = extract_data(helper_tab)

# 在 main 使用数据
fill_form(main_tab, data)
```

---

## 6. 高级能力

### 6.1 Stealth 模式

| 特性 | 实现方式 | 效果 |
|------|----------|------|
| 隐藏 webdriver | 修补 `navigator.webdriver` | 通过检测 |
| 伪造 UA | 自定义 User-Agent | 模拟真实浏览器 |
| 隐藏自动化标志 | CDP 注入 | 绕过反爬 |

### 6.2 等待策略

```python
# 1. 固定等待
time.sleep(2)

# 2. 等待元素出现
while True:
    snapshot = get_snapshot(tab_id)
    if find_element(snapshot, "button"):
        break
    time.sleep(0.5)

# 3. 等待页面加载
response = navigate(url)
time.sleep(2)  # 等待 JS 执行

# 4. 等待 AJAX
eval_script("""
    await new Promise(resolve => {
        const check = () => {
            if (window.dataLoaded) resolve();
            else setTimeout(check, 100);
        };
        check();
    })
""")
```

### 6.3 错误处理

```python
# 1. 元素未找到
try:
    click_element(ref)
except ElementNotFoundError:
    scroll_and_retry()

# 2. 页面超时
try:
    navigate(url, timeout=10)
except TimeoutError:
    refresh_page()

# 3. 网络错误
try:
    load_page()
except NetworkError:
    retry_with_backoff()
```

---

## 7. 与 AI 代理的集成

### 7.1 Accessibility Tree（核心优势）

```json
{
  "nodes": [
    {
      "ref": "e0",
      "role": "button",
      "name": "Submit",
      "focusable": true
    },
    {
      "ref": "e1",
      "role": "textbox",
      "name": "Username",
      "value": ""
    }
  ]
}
```

**优势：**
- 结构化数据，易于 AI 理解
- 稳定的引用（e0, e1...）
- 只包含可交互元素
- Token 消耗低

### 7.2 AI 决策流程

```
1. 获取 Accessibility Tree
   ↓
2. AI 分析页面结构
   ↓
3. AI 决定下一步操作
   ↓
4. 执行操作（click/type/scroll）
   ↓
5. 获取新的页面状态
   ↓
6. 重复 2-5 直到任务完成
```

### 7.3 Token 效率对比

| 方法 | Token 消耗 | 说明 |
|------|-----------|------|
| 截图 | ~15000 | 图像 Token 高 |
| HTML 源码 | ~8000 | 包含大量无用标签 |
| Accessibility Tree | ~3000 | 只有可交互元素 |
| 带上下文的 Tree | ~1000 | AI 记住了页面结构 |

---

## 8. 限制和注意事项

### 8.1 已知限制

| 限制 | 说明 | 解决方案 |
|------|------|----------|
| 文件上传路径 | 不支持绝对路径 | 使用相对路径或符号链接 |
| 复杂交互 | 拖放可能不完美 | 使用 JavaScript 模拟 |
| 动态内容 | 需要等待加载 | 添加等待逻辑 |
| 验证码 | 无法自动识别 | 需要人工介入或第三方服务 |

### 8.2 最佳实践

```python
# 1. 总是检查操作结果
response = click_element(ref)
if response.status_code != 200:
    handle_error()

# 2. 添加适当的等待
navigate(url)
time.sleep(2)  # 等待页面加载

# 3. 使用 Accessibility Tree 而非截图
snapshot = get_snapshot(tab_id)  # 更高效

# 4. 保存会话状态
# PinchTab 自动保存 Cookie 和 Profile

# 5. 错误重试
for attempt in range(3):
    try:
        perform_action()
        break
    except Exception as e:
        if attempt == 2:
            raise
        time.sleep(1)
```

---

## 9. 实战场景

### 9.1 表单填写

```python
# 1. 导航到表单页面
navigate(tab_id, "https://form.com")

# 2. 获取表单元素
snapshot = get_snapshot(tab_id)
username_ref = find_element(snapshot, role="textbox", name="Username")
password_ref = find_element(snapshot, role="textbox", name="Password")
submit_ref = find_element(snapshot, role="button", name="Submit")

# 3. 填写表单
type_text(tab_id, username_ref, "user@example.com")
type_text(tab_id, password_ref, "password123")

# 4. 提交
click_element(tab_id, submit_ref)
```

### 9.2 数据采集

```python
# 1. 导航到列表页
navigate(tab_id, "https://list.com")

# 2. 循环翻页
all_data = []
while True:
    # 提取当前页数据
    text = get_text(tab_id, mode="readable")
    data = parse_data(text)
    all_data.extend(data)
    
    # 查找下一页按钮
    snapshot = get_snapshot(tab_id)
    next_button = find_element(snapshot, name="Next")
    
    if not next_button:
        break
    
    # 点击下一页
    click_element(tab_id, next_button["ref"])
    time.sleep(2)
```

### 9.3 自动化测试

```python
# 1. 登录
login(tab_id, username, password)

# 2. 导航到功能页面
navigate(tab_id, "https://app.com/feature")

# 3. 执行操作
click_button(tab_id, "Create")
fill_form(tab_id, form_data)
click_button(tab_id, "Save")

# 4. 验证结果
text = get_text(tab_id)
assert "Success" in text

# 5. 截图记录
screenshot = get_screenshot(tab_id)
save_screenshot(screenshot, "test_result.jpg")
```

---

## 10. 总结

### 10.1 核心能力矩阵

| 能力类别 | 完整度 | AI 友好度 | Token 效率 |
|---------|--------|-----------|-----------|
| 导航操作 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 元素交互 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 信息提取 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 文件操作 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 会话管理 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| JS 执行 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |

### 10.2 适用场景

✅ **非常适合：**
- AI 代理浏览器自动化
- 表单填写和提交
- 数据采集和爬虫
- 自动化测试
- 社交媒体自动化
- RPA 流程自动化

⚠️ **需要注意：**
- 复杂的拖放操作
- 需要人工验证的场景（验证码）
- 实时性要求极高的场景

❌ **不适合：**
- 需要浏览器插件的场景
- 需要特殊浏览器功能的场景

---

**创建时间：** 2026-03-19 04:00  
**下次更新：** 发现新能力后
