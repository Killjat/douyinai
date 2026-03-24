# AI + PinchTab 双向协作架构

## 架构概述

新架构实现了 DeepSeek AI 和 PinchTab 的真正双向协作：

- **AIPlanner（大脑）**：感知页面状态、分析情况、决策操作、验证结果
- **ActionExecutor（手脚）**：执行操作、捕获结果、获取页面状态
- **TaskOrchestrator（控制器）**：协调循环、处理异常、记录历史

## 核心组件

### 1. AIPlanner（src/core/ai_planner.py）

**职责：**
- 感知页面状态（URL、标题、文本、元素）
- 根据当前状态规划下一步操作
- 验证操作结果
- 决定下一步（继续/重试/降级/完成）

**关键方法：**
```python
def plan_next_action(page_state: dict) -> dict
# 根据页面状态决策，返回操作

def verify_action_result(action: dict, result: dict, new_page_state: dict) -> dict
# 验证操作结果，决定下一步
```

### 2. ActionExecutor（src/core/action_executor.py）

**职责：**
- 执行 AI 决策的操作
- 捕获执行结果
- 获取页面状态
- 反馈执行信息

**支持的操作：**
- `navigate`: 导航到 URL
- `search_element`: 搜索页面元素
- `click`: 点击元素（支持 smart_click、evaluate_js、direct）
- `scroll`: 滚动页面
- `wait`: 等待
- `extract_data`: 提取数据
- `verify_result`: 验证结果

### 3. TaskOrchestrator（src/core/task_orchestrator.py）

**职责：**
- 初始化任务
- 循环执行：感知 → 决策 → 执行 → 验证
- 处理异常和错误
- 记录执行历史
- 判断任务完成

**循环流程：**
```
1. 感知：获取页面状态
2. 决策：AI 规划下一步操作
3. 执行：PinchTab 执行操作
4. 验证：AI 验证结果
5. 根据验证结果决定：继续/重试/降级/完成
```

## 与旧架构对比

### 旧架构问题

```python
# 硬编码查找按钮
for node in nodes:
    if "关注" in name:
        following_ref = node.get("ref")
        break

# 硬编码点击
result = self.pinchtab.smart_click(following_ref, ...)

# 硬编码验证
if "/follow" not in current_url:
    return {"success": False}

# AI 只做文本提取（在最后一步）
users = self._ai_extract_user_list(text, "关注", max_count)
```

**问题：**
1. AI 只是被动的文本提取工具
2. 点击操作是硬编码逻辑
3. 点击失败后无法智能重试
4. URL 验证是硬编码判断
5. 数据提取和验证是固定流程

### 新架构优势

```python
# AI 决定查找什么
action = ai.plan_next_action(page_state)
# 返回: {"action": "search_element", "params": {"target": "关注按钮"}}

# AI 决定怎么点击
action = ai.plan_next_action(page_state)
# 返回: {"action": "click", "params": {"ref": "...", "method": "smart_click"}}

# AI 验证结果
verification = ai.verify_action_result(action, result, new_state)
# 返回: {"success": True, "next_action": "extract_data"}
```

**优势：**
1. AI 是主动的决策者
2. 所有操作都由 AI 决策
3. 失败后 AI 自动分析原因并选择重试策略
4. AI 自动验证操作结果（特别是 URL 变化）
5. 灵活的任务执行流程

## 使用方式

### CLI 命令

```bash
# 获取关注列表
python cli.py account following --account cyberstroll跨境电商

# 获取粉丝列表
python cli.py account followers --account cyberstroll跨境电商

# 获取作品数据
python cli.py account works --account cyberstroll跨境电商
```

### 代码使用

```python
from src.services.account_service_v2 import AccountServiceV2

service = AccountServiceV2()
service.connect("cyberstroll跨境电商", headless=False)

# 获取关注列表
result = service.get_following_list(max_count=20)

# 获取粉丝列表
result = service.get_followers_list(max_count=20)

# 获取作品数据
result = service.get_works_analytics(max_count=20)
```

## 关键特性

### 1. 智能重试机制

当操作失败时：
- AI 分析失败原因
- 选择合适的重试策略
- 最多重试 3 次
- 支持降级方案

### 2. URL 验证

点击操作后：
- AI 自动验证 URL 是否正确跳转
- 关注按钮 → URL 必须包含 `/follow`
- 粉丝按钮 → URL 必须包含 `/fan` 或 `/followers`
- 验证失败则重试

### 3. 数据质量保证

提取数据前：
- AI 确认在正确的页面
- 不在正确的页面则不提取
- 确保数据准确后才完成任务

### 4. 完整的执行历史

每次操作都记录：
- 页面状态
- AI 决策
- 执行结果
- 验证结果

保存到 `data/sessions/` 目录。

## 任务流程示例

### 获取关注列表流程

```
1. 初始化：导航到用户主页
   ↓
2. AI 感知：当前在主页
   ↓
3. AI 决策：搜索"关注"按钮
   ↓
4. 执行：找到关注按钮
   ↓
5. AI 验证：找到了
   ↓
6. AI 决策：点击关注按钮
   ↓
7. 执行：smart_click 点击
   ↓
8. AI 验证：检查 URL 是否变化
   - URL 包含 /follow ✅ → 继续
   - URL 不包含 /follow ❌ → 重试
   ↓
9. AI 决策：等待页面加载
   ↓
10. 执行：等待 3 秒
    ↓
11. AI 感知：页面已加载
    ↓
12. AI 决策：提取用户列表数据
    ↓
13. 执行：获取页面文本
    ↓
14. AI 提取：解析用户信息
    ↓
15. AI 验证：数据质量检查
    ↓
16. AI 决策：完成任务
    ↓
17. 返回结果
```

## 文件结构

```
src/
├── core/
│   ├── pinchtab_client.py      # PinchTab API 封装
│   ├── ai_planner.py           # AI 决策引擎（新）
│   ├── action_executor.py      # PinchTab 执行层（新）
│   ├── task_orchestrator.py    # 任务循环控制器（新）
│   └── __init__.py
├── services/
│   ├── account_service.py      # 旧服务（保留兼容）
│   └── account_service_v2.py   # 新服务（使用双向协作）
cli.py                          # 更新为使用新服务
```

## 测试

运行测试脚本：

```bash
python test_new_architecture.py
```

测试内容：
1. 获取关注列表
2. 获取粉丝列表
3. 获取作品数据

## 总结

新架构实现了真正的 AI + PinchTab 双向协作：

- ✅ AI 作为大脑，智能决策每一步
- ✅ PinchTab 作为手脚，执行并反馈
- ✅ 失败自动分析原因并重试
- ✅ URL 验证确保页面正确跳转
- ✅ 数据质量保证
- ✅ 完整的执行历史记录

解决了旧架构的所有问题！
