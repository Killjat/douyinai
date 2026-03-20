# 项目架构文档

## 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                    CLI / API Layer                       │
│                     (cli.py)                             │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                 Service Layer                            │
│              (src/services/)                             │
│  ┌──────────────────────────────────────────────┐      │
│  │         LiveService                           │      │
│  │  - enter_and_chat()                          │      │
│  │  - connect()                                 │      │
│  └──────────────────────────────────────────────┘      │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                  Core Layer                              │
│               (src/core/)                                │
│  ┌─────────────────────┐  ┌──────────────────────┐     │
│  │  PinchTabClient     │  │   DouyinClient       │     │
│  │  - connect()        │  │   - search_live()    │     │
│  │  - navigate()       │  │   - enter_live()     │     │
│  │  - click()          │  │   - send_message()   │     │
│  │  - type_text()      │  │                      │     │
│  └─────────────────────┘  └──────────────────────┘     │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│              PinchTab Browser                            │
│           (http://localhost:9867)                        │
└──────────────────────────────────────────────────────────┘
```

## 模块说明

### 1. CLI Layer (命令行层)

**文件**: `cli.py`

**职责**:
- 解析命令行参数
- 调用服务层接口
- 输出结果

**示例**:
```bash
python cli.py chat 喜宝 "你好主播"
```

### 2. Service Layer (服务层)

**文件**: `src/services/live_service.py`

**职责**:
- 封装完整的业务流程
- 协调多个核心模块
- 处理业务逻辑

**核心方法**:
- `connect()` - 连接到浏览器实例
- `enter_and_chat()` - 完整的进入直播间并发送消息流程

### 3. Core Layer (核心层)

#### PinchTabClient

**文件**: `src/core/pinchtab_client.py`

**职责**:
- 封装 PinchTab HTTP API
- 提供浏览器控制能力
- 管理实例和标签页

**核心方法**:
- `connect()` - 连接或创建浏览器实例
- `navigate()` - 导航到 URL
- `get_snapshot()` - 获取页面元素树
- `click()` - 点击元素
- `type_text()` - 输入文本
- `press_key()` - 按键
- `screenshot()` - 截图

#### DouyinClient

**文件**: `src/core/douyin_client.py`

**职责**:
- 封装抖音相关操作
- 提供业务级别的抽象
- 依赖 PinchTabClient

**核心方法**:
- `search_live_room()` - 搜索直播间
- `find_live_room_link()` - 查找直播间链接
- `enter_live_room()` - 进入直播间
- `send_message()` - 发送消息

## 数据流

### 进入直播间并发送消息流程

```
1. CLI 接收命令
   ↓
2. LiveService.enter_and_chat()
   ↓
3. PinchTabClient.navigate() → 抖音首页
   ↓
4. DouyinClient.search_live_room() → 搜索
   ↓
5. DouyinClient.find_live_room_link() → 查找链接
   ↓
6. DouyinClient.enter_live_room() → 进入
   ↓
7. DouyinClient.send_message() → 发送消息
   ↓
8. 返回结果
```

## 配置管理

**文件**: `config.py`

**内容**:
- PinchTab 配置
- DeepSeek API 配置
- 抖音 URL 配置
- 数据目录配置

## 扩展性

### 添加新功能

1. **添加新的核心能力** → `src/core/`
2. **添加新的业务服务** → `src/services/`
3. **添加新的 CLI 命令** → `cli.py`

### 示例：添加点赞功能

```python
# 1. 在 DouyinClient 添加方法
def like_live_room(self) -> bool:
    """点赞直播间"""
    # 实现逻辑
    pass

# 2. 在 LiveService 添加方法
def enter_and_like(self, keyword: str) -> bool:
    """进入直播间并点赞"""
    # 调用 DouyinClient.like_live_room()
    pass

# 3. 在 CLI 添加命令
if command == "like":
    service.enter_and_like(keyword)
```

## 测试

**目录**: `tests/`

**运行测试**:
```bash
python tests/test_live_service.py
```

## 依赖关系

```
cli.py
  └── LiveService
        ├── PinchTabClient
        └── DouyinClient
              └── PinchTabClient
```

## 设计原则

1. **单一职责**: 每个模块只负责一件事
2. **依赖注入**: 通过构造函数传递依赖
3. **分层架构**: CLI → Service → Core
4. **可测试性**: 每层都可以独立测试
5. **可扩展性**: 易于添加新功能
