"""
AI + PinchTab 双向协作架构设计

架构理念：
- DeepSeek AI：大脑 - 负责感知、分析、决策
- PinchTab：手脚 - 负责执行、反馈
- 任务循环：感知 -> 决策 -> 执行 -> 反馈 -> 感知（闭环）

========================================
核心组件设计
========================================
"""

# ==================== 1. AI 决策引擎 ====================

class AIPlanner:
    """
    AI 决策引擎 - 系统的"大脑"

    职责：
    1. 感知页面状态（URL、文本、元素）
    2. 分析当前情况
    3. 决策下一步操作
    4. 验证操作结果
    5. 规划任务路径
    """

    def __init__(self, deepseek_client):
        self.deepseek = deepseek_client
        self.context = []  # 对话上下文
        self.task_goal = ""  # 任务目标

    def set_task_goal(self, goal: str):
        """设置任务目标"""
        self.task_goal = goal
        self._reset_context()

    def plan_next_action(self, page_state: dict) -> dict:
        """
        根据当前页面状态规划下一步操作

        返回格式：
        {
            "thought": "思考过程",
            "action": "操作类型",
            "params": {"key": "value"},
            "expected_result": "期望结果",
            "next_condition": "下一步的触发条件"
        }

        操作类型：
        - navigate: 导航到URL
        - click: 点击元素
        - scroll: 滚动页面
        - wait: 等待
        - extract: 提取数据
        - verify: 验证结果
        - complete: 任务完成
        - retry: 重试当前操作
        - fallback: 降级方案
        """
        pass

    def verify_action_result(self, action: dict, result: dict, new_page_state: dict) -> dict:
        """
        验证操作结果，决定下一步

        返回：
        {
            "success": bool,
            "reason": "原因",
            "next_action": "下一步操作",
            "confidence": 0.0-1.0
        }
        """
        pass


# ==================== 2. PinchTab 执行层 ====================

class ActionExecutor:
    """
    PinchTab 执行层 - 系统的"手脚"

    职责：
    1. 执行 AI 决策的操作
    2. 捕获执行结果
    3. 获取新的页面状态
    4. 反馈执行信息
    """

    def __init__(self, pinchtab_client):
        self.pinchtab = pinchtab_client

    def execute(self, action: dict) -> dict:
        """
        执行 AI 决策的操作

        返回：
        {
            "success": bool,
            "error": str,
            "execution_time": float,
            "evidence": {
                "before_url": str,
                "after_url": str,
                "screenshot": base64,
                "text": str
            }
        }
        """
        action_type = action.get("action")

        if action_type == "navigate":
            return self._execute_navigate(action)
        elif action_type == "click":
            return self._execute_click(action)
        elif action_type == "scroll":
            return self._execute_scroll(action)
        elif action_type == "wait":
            return self._execute_wait(action)
        elif action_type == "extract":
            return self._execute_extract(action)
        else:
            return {"success": False, "error": f"未知操作: {action_type}"}

    def get_page_state(self) -> dict:
        """
        获取当前页面完整状态

        返回：
        {
            "url": str,
            "title": str,
            "text": str,
            "elements": [
                {"ref": str, "role": str, "name": str, "value": str}
            ],
            "snapshot": dict,
            "screenshot": base64
        }
        """
        pass


# ==================== 3. 任务循环控制器 ====================

class TaskOrchestrator:
    """
    任务循环控制器 - 协调 AI 和 PinchTab

    职责：
    1. 初始化任务
    2. 循环执行：感知 -> 决策 -> 执行 -> 验证
    3. 处理异常和错误
    4. 记录执行历史
    5. 判断任务完成
    """

    def __init__(self, ai_planner: AIPlanner, executor: ActionExecutor):
        self.ai = ai_planner
        self.executor = executor
        self.max_iterations = 20
        self.history = []

    def execute_task(self, task: str) -> dict:
        """
        执行完整的任务

        流程：
        1. 设置任务目标
        2. 初始化页面
        3. 进入循环：
           a. 获取页面状态
           b. AI 规划下一步
           c. 执行操作
           d. 验证结果
           e. 更新上下文
        4. 返回结果
        """
        # 1. 设置目标
        self.ai.set_task_goal(task)

        # 2. 初始化
        initial_state = self.executor.get_page_state()

        # 3. 任务循环
        for iteration in range(self.max_iterations):
            # 3a. 感知：获取页面状态
            page_state = self.executor.get_page_state()

            # 3b. 决策：AI 规划下一步
            action = self.ai.plan_next_action(page_state)

            # 3c. 执行：PinchTab 执行操作
            result = self.executor.execute(action)

            # 3d. 验证：AI 验证结果
            new_state = self.executor.get_page_state()
            verification = self.ai.verify_action_result(action, result, new_state)

            # 3e. 记录历史
            self.history.append({
                "iteration": iteration,
                "page_state": page_state,
                "action": action,
                "result": result,
                "verification": verification
            })

            # 3f. 判断是否完成
            if action.get("action") == "complete":
                return self._build_success_result()
            elif verification.get("next_action") == "retry":
                continue
            elif verification.get("success") == False:
                # 处理失败
                if iteration > 3:  # 尝试3次后放弃
                    return self._build_failure_result(verification)

        # 超过最大迭代次数
        return self._build_timeout_result()


# ==================== 4. 具体任务实现 ====================

class AccountTaskAgent:
    """
    账号任务专用 Agent

    基于通用架构实现：
    - get_following_list
    - get_followers_list
    - get_works_analytics
    """

    def __init__(self, pinchtab_url, deepseek_api_key):
        # 初始化各层
        pinchtab_client = PinchTabClient(pinchtab_url)
        deepseek_client = OpenAI(api_key=deepseek_api_key, base_url="https://api.deepseek.com")

        self.ai = AIPlanner(deepseek_client)
        self.executor = ActionExecutor(pinchtab_client)
        self.orchestrator = TaskOrchestrator(self.ai, self.executor)

    def get_following_list(self, max_count: int = 20) -> dict:
        """
        获取关注列表

        任务目标：获取用户的关注列表，包含昵称、抖音号、地区、简介、直播状态

        AI 决策流程：
        1. 检查是否在主页 -> 不在则导航
        2. 查找"关注"按钮 -> 找不到则尝试其他方式
        3. 点击"关注" -> 失败则重试
        4. 验证URL是否跳转 -> 未跳转则重试
        5. 等待页面加载
        6. 提取用户列表
        7. 验证数据质量
        8. 完成
        """
        task = f"""获取关注列表，要求：
1. 最多提取 {max_count} 个用户
2. 每个用户包含：昵称、抖音号、地区、简介、直播状态
3. 确保在关注列表页面提取数据（URL包含 /follow）
4. 验证数据质量，确保数据准确"""

        return self.orchestrator.execute_task(task)

    def get_followers_list(self, max_count: int = 20) -> dict:
        """
        获取粉丝列表

        任务目标：获取用户的粉丝列表，包含昵称、抖音号、地区、简介、直播状态

        AI 决策流程：
        1. 检查是否在主页 -> 不在则导航
        2. 查找"粉丝"按钮 -> 找不到则尝试其他方式
        3. 点击"粉丝" -> 失败则重试
        4. 验证URL是否跳转 -> 未跳转则重试
        5. 等待页面加载
        6. 提取用户列表
        7. 验证数据质量
        8. 完成
        """
        task = f"""获取粉丝列表，要求：
1. 最多提取 {max_count} 个用户
2. 每个用户包含：昵称、抖音号、地区、简介、直播状态
3. 确保在粉丝列表页面提取数据（URL包含 /fan 或 /followers）
4. 验证数据质量，确保数据准确"""

        return self.orchestrator.execute_task(task)

    def get_works_analytics(self, max_count: int = 20) -> dict:
        """
        获取作品数据分析

        任务目标：获取用户的作品数据，包含标题、点赞数、评论数、分享数、发布时间

        AI 决策流程：
        1. 检查是否在主页 -> 不在则导航
        2. 查找"作品"标签 -> 找不到则尝试其他方式
        3. 点击"作品" -> 失败则重试
        4. 等待页面加载
        5. 检查是否有作品内容 -> 没有则滚动加载
        6. 提取作品列表
        7. 验证数据质量
        8. 完成
        """
        task = f"""获取作品数据分析，要求：
1. 最多提取 {max_count} 个作品
2. 每个作品包含：标题、点赞数、评论数、分享数、发布时间
3. 确保在作品标签页提取数据
4. 验证数据质量，确保数字准确"""

        return self.orchestrator.execute_task(task)


# ==================== 5. 架构对比 ====================

"""
旧架构问题：
1. AI 只是被动的文本提取工具
2. 点击操作是硬编码逻辑
3. 点击失败后无法智能重试
4. URL 验证是硬编码判断
5. 数据提取和验证是固定流程

新架构优势：
1. AI 是主动的决策者
2. 所有操作都由 AI 决策
3. 失败后 AI 自动分析原因并重试
4. AI 自动验证操作结果
5. 灵活的任务执行流程

对比示例：

旧架构（get_following_list）：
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
    return {"success": False, ...}

# AI 只做文本提取
users = self._ai_extract_user_list(text, "关注", max_count)
```

新架构（get_following_list）：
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

# AI 决定如何提取
action = ai.plan_next_action(page_state)
# 返回: {"action": "extract", "params": {"type": "user_list"}}
```
"""


# ==================== 6. 系统提示词设计 ====================

SYSTEM_PROMPT = """你是抖音自动化操作的 AI 智能体。

你的职责：
1. 分析页面状态，理解当前情况
2. 决策下一步操作
3. 验证操作结果
4. 处理异常情况
5. 规划任务路径

操作类型：
- navigate: 导航到指定 URL
- search_element: 搜索页面上的元素（根据名称、角色、属性）
- click: 点击元素（支持多种方法）
- scroll: 滚动页面
- wait: 等待页面加载
- extract_data: 提取页面数据
- verify_result: 验证操作结果
- complete: 任务完成
- retry: 重试当前操作
- fallback: 使用降级方案

决策原则：
1. 优先使用最可靠的方法
2. 失败后分析原因，智能选择重试策略
3. 始终验证操作结果
4. 记录思考过程
5. 确保数据质量

返回格式：
{
  "thought": "思考过程",
  "action": "操作类型",
  "params": {"参数": "值"},
  "expected_result": "期望看到什么",
  "next_condition": "成功后的下一步条件"
}

当前任务：{task}
"""


# ==================== 7. 关键改进点 ====================

"""
1. AI 参与整个流程，不只是最后一步
2. 每个操作都有 AI 决策、执行、验证三步
3. 失败后 AI 自动分析并选择重试策略
4. 支持多种操作方法，AI 根据情况选择
5. 完整的执行历史记录
6. 可解释的 AI 决策过程
7. 灵活的任务定义
8. 更好的错误处理和恢复机制
"""
