# 抖音自动化平台

AI 驱动的抖音自动化系统，支持直播间互动和视频上传

## 功能特性

- 🔐 自动登录抖音账号
- 👤 Profile 注册管理（支持抖音扫码登录）
- 🔍 搜索主播直播间
- 💬 自动发送消息互动
- 📹 自动上传视频
- 📦 批量视频上传
- 📸 全程截图记录
- 🏗️ 模块化工程架构
- 🤖 AI 驱动的智能操作

## 项目结构

```
.
├── src/                    # 源代码
│   ├── core/              # 核心模块
│   │   ├── pinchtab_client.py   # PinchTab 浏览器客户端
│   │   └── douyin_client.py     # 抖音操作客户端
│   └── services/          # 业务服务
│       ├── profile_service.py    # Profile 管理（新）
│       ├── live_service.py       # 直播间互动服务
│       ├── upload_service.py     # 上传服务
│       └── account_service.py    # 账号管理服务
├── data/                  # 数据目录
│   ├── screenshots/       # 截图
│   ├── sessions/          # 会话数据
│   └── conversations/     # 对话记录
├── cli.py                 # 命令行工具
├── register_profile.py     # Profile 注册脚本
└── .env                   # 环境变量
```

## 快速开始

### 1. 安装依赖

```bash
pip3 install requests python-dotenv openai
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
DEEPSEEK_API_KEY=your_api_key_here
```

### 3. 注册 Profile（推荐）

使用 CLI 命令注册新的 Profile：

```bash
# 注册新账号
python3 cli.py register

# 查看所有已注册账号
python3 cli.py profiles

# 删除指定账号
python3 cli.py delete-profile <名称>
```

或者使用独立脚本（向后兼容）：

```bash
python3 register_profile.py
```

### 4. 使用功能

注册 Profile 后，使用已保存的账号进行操作：

```bash
# 使用默认账号
python3 cli.py chat 喜宝

# 使用指定账号
python3 cli.py chat 喜宝 --account 张三
```

### 5. 进入直播间并发送消息

```bash
# 使用默认消息 "hello 我是ai"
python3 cli.py chat 喜宝

# 自定义消息
python3 cli.py chat 喜宝 "你好主播"
```

### 6. 上传视频

```bash
# 上传单个视频
python3 cli.py upload videos/test.mp4

# 上传视频并指定标题
python3 cli.py upload videos/test.mp4 "我的视频标题"

# 批量上传视频
python3 cli.py batch-upload videos/ "每日分享-"
```

## 核心模块说明

### PinchTabClient

浏览器控制客户端，封装了 PinchTab API 的所有操作：

- `connect()` - 连接或创建浏览器实例
- `navigate()` - 导航到指定 URL
- `get_snapshot()` - 获取页面元素树
- `click()` - 点击元素
- `type_text()` - 输入文本
- `screenshot()` - 截图

### ProfileService

账号 Profile 管理服务，提供完整的账号管理功能：

- `register_douyin_profile()` - 注册新的抖音 Profile
- `list_profiles()` - 列出所有 Profile
- `delete_profile()` - 删除指定 Profile
- `login_with_profile()` - 使用 Profile 登录

**推荐使用 CLI 命令：**

```bash
python3 cli.py register           # 注册新账号
python3 cli.py profiles            # 查看所有账号
python3 cli.py delete-profile <名称>  # 删除账号
```

### DouyinClient

抖音操作客户端，封装了抖音相关的业务逻辑：

- `search_live_room()` - 搜索直播间
- `find_live_room_link()` - 查找直播间链接
- `enter_live_room()` - 进入直播间
- `send_message()` - 发送消息

### LiveService

直播间互动服务，提供完整的业务流程：

- `connect()` - 连接到浏览器
- `enter_and_chat()` - 进入直播间并发送消息（完整流程）

### UploadService

视频上传服务，提供视频发布功能：

- `connect()` - 连接到浏览器
- `upload_video()` - 上传单个视频
- `batch_upload()` - 批量上传视频

## 工作流程

### Profile 注册流程

```
1. 创建临时 Profile
   ↓
2. 启动 PinchTab 实例（弹出浏览器）
   ↓
3. 导航到抖音登录页
   ↓
4. 用户扫码登录
   ↓
5. 提取账号昵称
   ↓
6. 重命名 Profile 为昵称
   ↓
7. 停止实例并保存登录状态
```

### 直播间互动流程

```
1. 登录抖音账号
   ↓
2. 导航到抖音首页
   ↓
3. 搜索主播名字
   ↓
4. 查找直播间链接
   ↓
5. 点击进入直播间
   ↓
6. 发送消息
   ↓
7. 截图保存
```

### 视频上传流程

```
1. 登录抖音账号
   ↓
2. 导航到上传页面
   ↓
3. 上传视频文件
   ↓
4. 填写标题和描述
   ↓
5. 点击发布
   ↓
6. 完成
```

## 技术栈

- **PinchTab** - 浏览器自动化
- **Python 3** - 开发语言
- **Requests** - HTTP 客户端
- **DeepSeek AI** - AI 能力（可选）

## 注意事项

1. **注册账号：** 使用 `python cli.py register` 注册新账号
2. **PinchTab 服务：** 确保 PinchTab 服务运行在 `http://localhost:9867`
3. **多账号管理：** 可以注册多个账号，通过 `--account` 参数切换
4. **数据保存：** Profile 数据由 PinchTab 管理，无需手动处理
5. **截图目录：** 截图保存在 `data/screenshots/` 目录
6. **详细文档：** 查看 [Profile服务集成说明](docs/Profile服务集成说明.md)

## 开发计划

- [x] 直播间互动功能
- [x] 视频上传功能
- [x] 批量上传功能
- [x] Profile 管理功能
- [x] 多账号支持
- [ ] AI 智能回复生成
- [ ] 互动数据分析
- [ ] Web 管理界面
- [ ] 定时任务调度

## License

MIT
