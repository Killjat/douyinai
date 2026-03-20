# Bugfix Requirements Document

## Introduction

本文档描述了抖音直播间互动功能中 PinchTab 点击操作失效的 bug 修复需求。该 bug 导致核心功能完全无法使用：无法进入直播间、无法发送消息、无法完成互动。

**核心功能：** 自动刷短视频，进入直播间，检测欢迎语，AI 生成回复并发送消息

**当前状态：**
- DeepSeek 能正确识别页面元素（搜索框、直播间链接），解析准确率高
- 已建立训练数据收集系统（`data/training/live_room_clicks.jsonl`）
- 但所有点击操作都失败，导致功能无法使用

**影响范围：**
- 无法进入直播间（成功率 0%）
- 无法完成核心互动流程
- PinchTab 实例不稳定，频繁卡住

## Bug Analysis

### Current Behavior (Defect)

1.1 WHEN 使用 PinchTab 的 click action 点击直播间链接 THEN 点击操作无响应，URL 不变化，无法进入直播间

1.2 WHEN 使用 PinchTab 的 click action 点击直播间图片 THEN 点击操作无响应，URL 不变化，无法进入直播间

1.3 WHEN 使用 PinchTab 的 click action 点击搜索框或搜索按钮 THEN 点击操作无响应，搜索功能无法触发

1.4 WHEN PinchTab 实例运行一段时间后 THEN 实例状态显示 "running" 但实际无法响应（HTTP 502/503），bridge 进程变成僵尸进程

1.5 WHEN 尝试多次点击操作后 THEN 所有点击尝试的成功率为 0%，没有任何点击生效

### Expected Behavior (Correct)

2.1 WHEN 使用点击操作点击直播间链接 THEN 系统 SHALL 成功进入直播间，URL 变化为 `https://live.douyin.com/[直播间ID]`

2.2 WHEN 使用点击操作点击直播间图片 THEN 系统 SHALL 成功进入直播间，URL 变化为 `https://live.douyin.com/[直播间ID]`

2.3 WHEN 使用点击操作点击搜索框 THEN 系统 SHALL 成功激活搜索框，允许输入文本

2.4 WHEN 使用点击操作点击搜索按钮或按回车键 THEN 系统 SHALL 成功触发搜索，显示搜索结果页面

2.5 WHEN PinchTab 实例运行时 THEN 系统 SHALL 保持实例健康状态，能够正常响应所有 API 请求

2.6 WHEN 点击操作执行后 THEN 系统 SHALL 提供可验证的反馈（URL 变化、页面内容变化、或明确的错误信息）

### Unchanged Behavior (Regression Prevention)

3.1 WHEN DeepSeek 分析页面元素 THEN 系统 SHALL CONTINUE TO 正确识别搜索框、直播间链接等可交互元素

3.2 WHEN 使用 PinchTab 的 navigate action 导航到 URL THEN 系统 SHALL CONTINUE TO 成功加载目标页面

3.3 WHEN 使用 PinchTab 的 type action 输入文本 THEN 系统 SHALL CONTINUE TO 成功输入文本到指定元素

3.4 WHEN 使用 PinchTab 的 screenshot action 截图 THEN 系统 SHALL CONTINUE TO 成功获取页面截图

3.5 WHEN 使用 PinchTab 的 snapshot action 获取页面元素 THEN 系统 SHALL CONTINUE TO 成功返回页面的 Accessibility Tree

3.6 WHEN 使用 diagnose.py 工具清理不健康实例 THEN 系统 SHALL CONTINUE TO 成功杀死僵尸进程并恢复服务

3.7 WHEN 训练数据收集系统记录点击尝试 THEN 系统 SHALL CONTINUE TO 正确保存每次尝试的详细信息到 JSONL 文件
