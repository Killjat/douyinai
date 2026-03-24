# 🚀 AI 自动化平台

> 用 AI 重新定义社交媒体运营效率

一个 **AI 驱动的智能自动化平台**，让抖音运营触手可及。通过命令行即可完成复杂操作，大幅提升运营效率。

---

## ✨ 核心价值

### 🤖 三层分工架构

```
AI（DeepSeek）  →  指挥层：决策下一步做什么
PinchTab        →  执行层：控制浏览器导航、点击、输入
JS DOM          →  整理层：精确读取页面结构，输出干净数据
```

这套架构的关键洞察：**不依赖 API，直接读 DOM**。页面渲染什么，我们就读什么，稳定且不受接口限制。

### ⚡ 已实现功能

| 功能 | 命令 | 说明 |
|------|------|------|
| 账号注册 | `register` | 扫码登录，自动保存 Profile |
| 账号信息 | `account info` | 昵称、抖音号、粉丝/关注/获赞/作品数 |
| 关注列表 | `account following` | 支持滚动加载，可选详情+评论 |
| 粉丝列表 | `account followers` | 支持滚动加载，可选详情+评论 |
| 作品数据 | `account works` | 视频+图文，可选带评论 |
| 直播互动 | `chat` | 登录态进入直播间，发送消息 |
| 视频上传 | `upload` | 单个/批量上传 |

---

## 🚦 快速开始

### 1. 环境准备

```bash
# 安装依赖
pip install -r requirements.txt

# 启动 PinchTab（浏览器控制服务，需保持后台运行）
# 默认监听 http://localhost:9867
```

### 2. 注册账号

```bash
python3 cli.py register
```

扫码登录后，Profile 自动保存。查看已有账号：

```bash
python3 cli.py profiles
```

### 3. 所有命令都需要 `--account`

```bash
# ✅ 正确
python3 cli.py account info --account cyberstroll跨境电商

# ❌ 错误（不指定账号会报错）
python3 cli.py account info
```

---

## 📖 命令详解

### 账号管理

```bash
# 基本信息：昵称、抖音号、粉丝数、关注数、获赞数、作品数
python3 cli.py account info --account cyberstroll跨境电商

# 关注列表（默认20个）
python3 cli.py account following --account cyberstroll跨境电商
python3 cli.py account following 50 --account cyberstroll跨境电商

# 关注列表 + 进入每个人主页看详情
python3 cli.py account following-detail --account cyberstroll跨境电商

# 关注列表 + 详情 + 最新评论
python3 cli.py account following-comments --account cyberstroll跨境电商

# 粉丝列表
python3 cli.py account followers --account cyberstroll跨境电商

# 粉丝列表 + 详情
python3 cli.py account followers-detail --account cyberstroll跨境电商

# 粉丝列表 + 详情 + 评论
python3 cli.py account followers-comments --account cyberstroll跨境电商

# 作品列表（视频+图文）
python3 cli.py account works --account cyberstroll跨境电商

# 作品 + 每个作品的评论
python3 cli.py account works-comments --account cyberstroll跨境电商

# AI 驱动（自然语言描述任务）
python3 cli.py account '编辑个人简介为：AI自动化专家' --account cyberstroll跨境电商
```

### 直播间互动

```bash
# 进入直播间并发送默认消息
python3 cli.py chat 陈北北 --account cyberstroll跨境电商

# 指定消息内容
python3 cli.py chat 陈北北 '主播好！' --account cyberstroll跨境电商
```

> **关键经验**：直接 `navigate('https://live.douyin.com/xxx')` 会以隐身用户身份进入，无法发消息。
> 必须走点击流程（关注列表头像 或 搜索结果卡片），才能以登录用户身份进入直播间。

进入直播间有两条路：

**方式1：关注列表**
- 导航到 `www.douyin.com/follow`
- 找 `data-e2e="follow-slide-avatar"` 中 href 含 `live.douyin.com` 的头像
- 点击头像进入（主播开播时头像上有直播标识）

**方式2：搜索**
- 导航到 `www.douyin.com/search/{keyword}?type=live`
- 找 `a[href*="live.douyin.com"]` 的直播卡片链接
- 点击进入

输入框选择器：`.zone-container[contenteditable="true"]`，发送用 Enter 键或点击发送按钮。

### 视频上传

```bash
# 上传单个视频
python3 cli.py upload videos/test.mp4 --account cyberstroll跨境电商

# 指定标题
python3 cli.py upload videos/test.mp4 '我的视频标题' --account cyberstroll跨境电商

# 批量上传目录下所有视频
python3 cli.py batch-upload videos/ --account cyberstroll跨境电商

# 批量上传并加标题前缀
python3 cli.py batch-upload videos/ '每日分享-' --account cyberstroll跨境电商
```

### Profile 管理

```bash
# 注册新账号（扫码登录）
python3 cli.py register

# 列出所有 Profile
python3 cli.py profiles

# 删除 Profile
python3 cli.py delete-profile 张三
```

---

## 🏗️ 项目结构

```
ai-automation-platform/
├── cli.py                    # 命令行入口
├── config.py                 # 配置管理
├── src/
│   ├── core/
│   │   ├── pinchtab_client.py    # PinchTab 浏览器控制客户端
│   │   └── douyin_client.py      # 抖音基础操作封装
│   └── services/
│       ├── live_service.py       # 直播间互动（进入+发消息）
│       ├── account_service.py    # 账号管理（信息/关注/粉丝/作品）
│       ├── upload_service.py     # 视频上传
│       └── profile_service.py    # Profile 注册/管理
├── data/
│   ├── conversations/        # 对话记录
│   ├── screenshots/          # 操作截图
│   └── sessions/             # 会话数据
└── docs/                     # 详细文档
```

---

## 🔧 技术栈

- **Python 3** — 主语言
- **PinchTab** — 浏览器自动化控制（替代 Selenium/Playwright）
- **JS DOM** — 页面数据提取（直接在浏览器上下文执行）
- **DeepSeek** — AI 指挥层（自然语言 → 操作序列）

---

## 📝 可用 Profiles

```
cyberstroll跨境电商   # 主账号
default
douyin_uploader
```

---

## 📚 文档

- [账号管理功能说明](docs/账号管理功能说明.md)
- [抖音账号管理实践](docs/抖音账号管理实践.md)
- [进入直播间方法说明](docs/进入直播间方法说明.md)
- [架构设计](docs/ARCHITECTURE.md)
- [使用指南](docs/USAGE.md)
