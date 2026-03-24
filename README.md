# 🚀 AI 自动化平台

> 用 AI 重新定义社交媒体运营效率

一个**AI 驱动的智能自动化平台**，让社交媒体运营触手可及。通过自然语言命令即可完成复杂操作，大幅提升运营效率，释放你的创造力。

## ✨ 核心价值

### 🤖 AI 智能驱动
- **自然语言交互**：用描述性语言告诉 AI 你想做什么，它自动帮你完成
- **智能页面理解**：AI 自动识别页面元素，精准定位目标
- **自适应操作**：根据页面变化动态调整策略，无需人工干预

### ⚡ 极致效率
- **一键操作**：复杂流程简化为单条命令
- **批量处理**：支持多账号、多视频、多任务并发
- **自动化闭环**：从登录到执行全程自动，无需人工介入

### 🎯 多场景覆盖
- **直播间互动**：自动搜索、进入直播间并发送消息
- **内容分发**：智能上传视频，自动填写标题描述
- **账号管理**：查看主页信息、编辑资料、分析粉丝数据
- **数据洞察**：获取关注列表、作品分析、粉丝详情

## 🎬 应用场景

### 📱 个人创作者
```bash
# 3 秒上传今日视频
python3 cli.py upload videos/daily_vlog.mp4 "我的日常分享"

# 自动与粉丝互动
python3 cli.py chat 粉丝直播间 "感谢大家的支持！"
```

### 🏢 团队运营
```bash
# 批量管理多账号内容分发
for account in 张三 李四 王五; do
  python3 cli.py upload videos/content.mp4 "品牌宣传" --account $account
done

# 实时监控关注列表的直播状态
python3 cli.py account following --account 品牌主账号
```

### 🔬 数据分析师
```bash
# 分析作品数据表现
python3 cli.py account works --account 运营账号

# 获取粉丝画像
python3 cli.py account followers --account 主账号
```

## 🛠️ 技术亮点

### AI + 浏览器自动化
- **DeepSeek AI** 提供智能决策能力
- **PinchTab** 提供浏览器控制能力
- 两者结合，实现真正意义上的"人机协同"

### 工程化架构
```
CLI Layer     ← 用户友好的命令行接口
    ↓
Service Layer ← 业务逻辑封装
    ↓
Core Layer    ← 核心能力抽象
```

### 多账号管理系统
- Profile 隔离，互不干扰
- 扫码登录，一次配置永久使用
- 支持账号切换和并发操作

## 🎯 快速体验

### 第一步：注册账号
```bash
# 扫码登录，一键配置
python3 cli.py register
```

### 第二步：开始使用
```bash
# 直播间互动
python3 cli.py chat 主播名字

# 上传视频
python3 cli.py upload video.mp4

# 查看账号数据
python3 cli.py account following
```

就这么简单！🎉

<details>
<summary><b>📖 详细部署指南（点击展开）</b></summary>

### 系统要求
- Python 3.8+
- PinchTab 服务运行在 `http://localhost:9867`

### 安装步骤

1. **安装依赖**
```bash
pip3 install -r requirements.txt
```

2. **配置 AI（可选，但推荐）**
创建 `.env` 文件：
```bash
DEEPSEEK_API_KEY=your_api_key_here
```

3. **安装 PinchTab**
- 下载 PinchTab：[官方下载页面](https://pinchtab.com/)
- 启动服务后确保运行在 `http://localhost:9867`

</details>

## 💡 使用示例

### 🎯 直播间互动
```bash
# 进入指定主播直播间并发送消息
python3 cli.py chat 喜宝 "你好主播！"

# 使用特定账号
python3 cli.py chat 粉丝直播间 "感谢支持" --account 运营账号A
```

### 📹 内容分发
```bash
# 上传单个视频
python3 cli.py upload videos/product_demo.mp4 "产品演示视频"

# 批量上传，自动添加序号
python3 cli.py batch-upload videos/daily/ "每日分享-"

# 多账号分发
python3 cli.py upload video.mp4 "品牌宣传" --account 账号A
python3 cli.py upload video.mp4 "品牌宣传" --account 账号B
```

### 📊 数据分析
```bash
# 查看关注列表及直播状态
python3 cli.py account following

# 获取粉丝详细信息
python3 cli.py account followers

# 分析作品数据
python3 cli.py account works
```

### 👤 账号管理
```bash
# AI 驱动的智能操作
python3 cli.py account "查看我的主页信息"
python3 cli.py account "编辑个人简介为：AI自动化专家"

# 多账号管理
python3 cli.py profiles                    # 查看所有账号
python3 cli.py delete-profile 旧账号        # 删除账号
```

## 🏗️ 项目架构

```
┌─────────────────────────────────────┐
│         用户命令行 (CLI)             │
│     python cli.py <command>         │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│       业务服务层 (Services)          │
│  • LiveService  - 直播互动          │
│  • UploadService - 内容分发          │
│  • AccountService - 账号管理        │
│  • ProfileService - 身份管理         │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│        核心能力层 (Core)             │
│  • PinchTabClient - 浏览器控制      │
│  • DouyinClient - 业务抽象          │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│      AI 智能决策 (DeepSeek)         │
│     智能页面理解 + 自动化操作        │
└─────────────────────────────────────┘
```

## 🔧 技术栈

| 技术 | 用途 |
|------|------|
| **Python 3.8+** | 开发语言 |
| **PinchTab** | 浏览器自动化引擎 |
| **DeepSeek AI** | 智能决策引擎 |
| **requests** | HTTP 通信 |

## 📈 功能进展

### ✅ 已实现
- 🎯 直播间智能搜索与互动
- 📹 视频自动上传与批量分发
- 👤 多账号 Profile 管理
- 📊 账号数据分析（关注/粉丝/作品）
- 🤖 AI 驱动的智能操作
- 🏗️ 模块化工程架构

### 🚀 规划中
- 💬 AI 智能评论与回复
- 📈 数据可视化仪表盘
- 🌐 Web 管理界面
- ⏰ 定时任务调度系统
- 🔍 跨平台支持（小红书、快手等）

## 🌟 核心优势

### 1. 真正的智能化
不是简单的脚本自动化，而是**理解页面语义**的 AI 驱动。即使页面布局变化，系统也能自动适应。

### 2. 零学习成本
用**自然语言**描述任务，无需编写代码或学习复杂配置。

### 3. 生产级质量
- 完善的错误处理
- 全程截图记录
- 自动资源清理
- 模块化可扩展

### 4. 开放可扩展
清晰的架构设计，轻松添加新功能、新平台支持。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 License

MIT License

---

**用 AI 赋能内容创作，让自动化更简单** 🚀
