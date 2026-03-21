# 抖音自动化平台

AI 驱动的抖音自动化系统，支持直播间互动和视频上传

> 📖 **快速开始**: 查看 [QUICK_START.md](QUICK_START.md) 5 分钟上手指南  
> 📋 **更新日志**: 查看 [CHANGELOG.md](CHANGELOG.md) 了解最新变更  
> 🏗️ **项目结构**: 查看 [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md) 了解详细结构

## 功能特性

- 🔐 自动登录抖音账号
- 🔍 搜索主播直播间
- 💬 自动发送消息互动
- 📹 自动上传视频
- 📦 批量视频上传
- 📸 全程截图记录
- 🏗️ 模块化工程架构

## 项目结构

```
.
├── src/                    # 源代码（工程化）
│   ├── core/              # 核心模块
│   │   ├── pinchtab_client.py   # PinchTab 浏览器客户端
│   │   └── douyin_client.py     # 抖音操作客户端
│   └── services/          # 业务服务
│       ├── live_service.py      # 直播间互动服务
│       └── upload_service.py    # 视频上传服务
├── scripts/               # 脚本和工具
│   ├── tools/            # 工具脚本（实例管理、Profile 管理）
│   ├── tests/            # 测试脚本
│   └── legacy/           # 旧代码和历史文档
├── data/                  # 数据目录
│   ├── screenshots/       # 截图
│   ├── sessions/          # 会话数据（cookies）
│   └── conversations/     # AI 对话记录
├── docs/                  # 文档
│   ├── ARCHITECTURE.md    # 架构说明
│   ├── USAGE.md          # 使用指南
│   ├── 实例管理最佳实践.md  # 实例管理
│   ├── 多账号并发管理.md    # 多账号架构
│   └── Profile数据说明.md  # Profile 数据
├── cli.py                 # 命令行工具（主入口）
├── login_douyin_user.py   # 登录脚本
├── config.py              # 配置文件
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

### 3. 登录抖音账号

```bash
python3 login_douyin_user.py
```

按提示扫码登录，登录状态会自动保存。

### 4. 进入直播间并发送消息

```bash
# 使用默认消息 "hello 我是ai"
python3 cli.py chat 喜宝

# 自定义消息
python3 cli.py chat 喜宝 "你好主播"
```

### 5. 上传视频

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

## 工具脚本

项目提供了一系列工具脚本用于系统维护和管理，位于 `scripts/` 目录：

### 健康检查

```bash
# 检查系统健康状态（实例和 profile 数量）
python3 scripts/tools/check_health.py
```

### 实例管理

```bash
# 停止所有运行中的实例
python3 scripts/tools/stop_all_instances.py

# 清理实例（交互式）
python3 scripts/tools/cleanup_instances.py
```

### Profile 管理

```bash
# 清理 profiles（交互式）
python3 scripts/tools/cleanup_profiles.py

# 自动重命名 profile（根据抖音账号名）
python3 scripts/tools/auto_rename_profile.py

# 手动重命名 profile
python3 scripts/tools/rename_profile.py <新名字>
```

详细说明请查看 [scripts/README.md](scripts/README.md)

## 注意事项

1. 需要先运行 `login_douyin_user.py` 登录账号
2. 登录状态保存在 `data/sessions/douyin_cookies.json`
3. 截图保存在 `data/screenshots/` 目录
4. 确保 PinchTab 服务运行在 `http://localhost:9867`

## 开发计划

- [x] 直播间互动功能
- [x] 视频上传功能
- [x] 批量上传功能
- [x] 多账号管理
- [x] 实例自动清理
- [x] Profile 管理工具
- [x] 系统健康监控
- [ ] AI 智能回复生成
- [ ] 互动数据分析
- [ ] Web 管理界面
- [ ] 定时任务调度
- [ ] 云端部署方案

## License

MIT
