# 架构优化记录 v2.0

## 优化目标

根据实际执行数据 `session_20260324_164744.json` 中的问题，优化 AI + PinchTab 双向协作架构。

---

## 发现的问题

### 问题 1：refresh 操作未实现
**现象**：迭代6中 AI 决策使用 `refresh` 操作，但 ActionExecutor 不支持
```
"error": "未知操作类型: refresh"
```

**影响**：页面异常时无法刷新，导致任务失败

### 问题 2：页面状态异常处理不当
**现象**：迭代3-5中，滚动后页面状态变为空（URL=""，title=""，text=""）

**执行流程**：
```
迭代3: scroll(500px) → 页面状态异常
迭代4: navigate → 仍然异常
迭代5: wait(3秒) → 仍然异常
迭代6: refresh → 不支持 → 任务失败
```

**根本原因**：
- 页面状态获取失败时，AI 没有优先使用 refresh
- 直接重新导航也无法恢复
- 缺少快速恢复机制

### 问题 3：重试策略不够智能
**现象**：连续7次迭代，没有重试计数和智能降级

**问题**：
- 没有检测连续失败
- 没有根据失败次数调整策略
- 直接达到最大迭代次数退出

---

## 优化方案

### 优化 1：实现 refresh 操作

**文件**: `src/core/action_executor.py`

**添加 `_execute_refresh` 方法**：
```python
def _execute_refresh(self, params: Dict[str, Any]) -> Dict[str, Any]:
    """刷新页面"""
    before_url = self._get_current_url()

    # 使用 JavaScript 刷新页面
    js_code = "location.reload();"

    response = self.pinchtab.session.post(
        f"{self.pinchtab.base_url}/tabs/{self.pinchtab.tab_id}/evaluate",
        json={"expression": js_code},
        timeout=10
    )

    time.sleep(2)  # 等待页面重新加载

    after_url = self._get_current_url()

    return {
        "success": response.status_code == 200,
        "before_url": before_url,
        "after_url": after_url
    }
```

**在 `execute` 方法中添加分支**：
```python
elif action_type == "refresh":
    result = self._execute_refresh(params)
```

---

### 优化 2：页面状态异常快速检测

**文件**: `src/core/ai_planner.py`

**添加 `_is_page_state_broken` 方法**：
```python
def _is_page_state_broken(self, page_state: Dict[str, Any]) -> bool:
    """检测页面状态是否异常"""
    url = page_state.get("url", "")
    title = page_state.get("title", "")
    text = page_state.get("text", "")
    elements = page_state.get("elements", [])

    # 如果 URL、标题、文本都为空，且没有元素，说明页面异常
    if not url and not title and not text and not elements:
        return True

    return False
```

**在 `plan_next_action` 中添加快速检测**：
```python
def plan_next_action(self, page_state: Dict[str, Any]) -> Dict[str, Any]:
    # 检测页面状态异常
    if self._is_page_state_broken(page_state):
        print("  ⚠️  检测到页面状态异常，尝试快速恢复")
        return {
            "thought": "页面状态异常（URL为空或页面未加载），先尝试刷新页面恢复",
            "action": "refresh",
            "params": {},
            "expected_result": "页面刷新后恢复正常",
            "next_condition": "URL 和标题恢复正常"
        }
    
    # 正常的 AI 决策流程...
```

**效果**：
- 在 AI 调用前先检测页面状态
- 异常时立即返回 refresh 操作，节省 AI 调用时间
- 避免在异常页面上浪费决策资源

---

### 优化 3：增强 refresh 操作的处理逻辑

**文件**: `src/core/task_orchestrator.py`

**在执行 refresh 后添加验证和降级**：
```python
# 特殊处理：如果是 refresh 操作，需要等待更长时间
if action.get("action") == "refresh":
    time.sleep(3)  # 等待刷新完成
    # 验证刷新后页面是否恢复
    new_state = self.executor.get_page_state()
    if self.ai._is_page_state_broken(new_state):
        print("  ⚠️  刷新后页面仍然异常，尝试重新导航")
        # 强制导航到初始URL
        nav_result = self.executor.execute({
            "action": "navigate",
            "params": {"url": initial_url}
        })
        if nav_result.get("success"):
            time.sleep(2)
```

**效果**：
- refresh 后自动验证是否恢复
- 如果刷新失败，自动降级为重新导航
- 双重保障，提高成功率

---

### 优化 4：智能重试计数

**文件**: `src/core/task_orchestrator.py`

**添加重试计数器**：
```python
# 检测连续失败
if not verification.get("success", False):
    self.retry_count += 1
    print(f"  🔄 失败计数: {self.retry_count}/{self.max_retries}")

    if self.retry_count >= self.max_retries:
        print("\n" + "="*70)
        print("❌ 重试次数超限，任务失败")
        print("="*70)
        return self._build_failure_result(
            f"重试次数超限: {verification.get('reason', '未知原因')}",
            self.history
        )
else:
    # 成功后重置计数
    self.retry_count = 0
```

**效果**：
- 跟踪连续失败次数
- 成功后自动重置计数
- 达到阈值后主动终止，避免无限循环

---

### 优化 5：更新系统提示词

**文件**: `src/core/ai_planner.py`

**在系统提示词中添加 refresh 操作**：
```
操作类型：
- navigate: 导航到指定 URL
- search_element: 搜索页面上的元素
- click: 点击元素
- scroll: 滚动页面
- wait: 等待页面加载
- refresh: 刷新当前页面（使用 JavaScript location.reload()）  # 新增
- extract_data: 提取页面数据
- verify_result: 验证操作结果
- complete: 任务完成
- retry: 重试当前操作
- fallback: 使用降级方案
```

**添加决策原则**：
```
决策原则：
...
8. 如果页面状态异常（URL为空、标题为空、文本为空），优先尝试 refresh 而不是重新导航
9. refresh 后仍然异常，才考虑重新导航到目标 URL
```

---

## 优化效果对比

### 优化前（session_20260324_164744.json）

```
迭代3: scroll → 页面异常
迭代4: navigate → 仍然异常（无验证）
迭代5: wait → 仍然异常（无验证）
迭代6: refresh → 不支持 → 任务失败
总耗时: ~7秒
结果: 失败
```

### 优化后（预期）

```
迭代1-2: 正常流程
迭代3: scroll → 页面异常
迭代4: 检测到异常 → 快速 refresh → 等待3秒 → 验证恢复 → 继续
或者：
迭代4: refresh → 仍然异常 → 自动降级 navigate → 验证恢复 → 继续
总耗时: ~10秒
结果: 成功（更高的容错性）
```

---

## 关键改进总结

| 优化项 | 优化前 | 优化后 |
|--------|--------|--------|
| refresh 操作 | 不支持 | 完整实现 + 验证 |
| 异常检测 | 依赖 AI 决策 | 快速检测 + 立即响应 |
| 失败恢复 | 单一策略 | refresh → navigate 双重保障 |
| 重试控制 | 无计数 | 智能计数 + 自动重置 |
| 决策效率 | AI 调用异常页面 | 跳过 AI，直接 refresh |

---

## 测试建议

1. **测试 refresh 功能**：
   ```bash
   python3 cli.py account followers --account cyberstroll跨境电商
   ```

2. **验证异常恢复**：
   - 观察日志中是否出现 "检测到页面状态异常"
   - 检查是否自动执行 refresh
   - 确认 refresh 后是否恢复正常

3. **对比会话数据**：
   - 检查 `data/sessions/` 目录中的新会话文件
   - 对比优化前后的迭代次数和成功率

---

## 后续优化方向

1. **更智能的滚动策略**：根据页面内容智能判断滚动距离
2. **元素等待机制**：添加元素可见性检测，避免过早操作
3. **性能优化**：减少不必要的 AI 调用，缓存页面状态
4. **错误分类**：区分网络错误、页面错误、逻辑错误，针对性处理
