# 快速开始

## 5 分钟上手指南

### 1. 安装依赖

```bash
make install
# 或
pip3 install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件（如果使用 AI 功能）：

```bash
DEEPSEEK_API_KEY=your_api_key_here
```

### 3. 登录抖音账号

```bash
make login
# 或
python3 login_douyin_user.py
```

按提示扫码登录，登录状态会自动保存。

### 4. 使用功能

#### 进入直播间并发送消息

```bash
make chat
# 输入主播名字，例如：喜宝

# 或直接指定
python3 cli.py chat 喜宝
python3 cli.py chat 喜宝 "你好主播"
```

#### 上传视频

```bash
make upload
# 输入视频路径

# 或直接指定
python3 cli.py upload videos/test.mp4
python3 cli.py upload videos/test.mp4 "我的视频标题"
```

#### 批量上传视频

```bash
python3 cli.py batch-upload videos/ "每日分享-"
```

#### 管理抖音账号

```bash
# 查看主页信息
python3 cli.py account "查看我的主页信息"

# 编辑个人简介
python3 cli.py account "编辑个人简介为：AI自动化专家"

# 查看关注列表
python3 cli.py account "查看我的关注列表"

# 使用指定账号
python3 cli.py account "查看主页" --account 张三
```

### 5. 系统维护

#### 检查系统健康

```bash
make health
```

#### 停止所有实例

```bash
make stop-instances
```

#### 清理系统

```bash
make cleanup
```

## 常用命令

### 基础功能

| 命令 | 说明 |
|------|------|
| `make help` | 查看所有命令 |
| `make login` | 登录抖音账号 |
| `make chat` | 进入直播间并发送消息 |
| `make upload` | 上传单个视频 |
| `make batch-upload` | 批量上传视频 |
| `make account` | 管理抖音账号 |

### 维护命令

| 命令 | 说明 |
|------|------|
| `make health` | 检查系统健康状态 |
| `make stop-instances` | 停止所有运行中的实例 |
| `make cleanup` | 清理实例和 profiles |

### 开发命令

| 命令 | 说明 |
|------|------|
| `make test` | 运行测试 |
| `make clean` | 清理临时文件 |

## 多账号使用

### 添加新账号

1. 登录新账号：
   ```bash
   python3 login_douyin_user.py
   ```

2. 重命名 profile：
   ```bash
   python3 scripts/tools/auto_rename_profile.py
   # 或手动指定名字
   python3 scripts/tools/rename_profile.py 张三
   ```

### 使用指定账号

```bash
# 使用账号 A
python3 cli.py chat 主播名 --account 张三

# 使用账号 B
python3 cli.py upload video.mp4 --account 李四
```

## 目录结构

```
.
├── src/                    # 工程化源代码
│   ├── core/              # 核心模块
│   └── services/          # 业务服务
├── scripts/               # 脚本和工具
│   ├── tools/            # 工具脚本
│   ├── tests/            # 测试脚本
│   └── legacy/           # 旧代码
├── data/                  # 数据目录
│   ├── screenshots/       # 截图
│   ├── sessions/          # Cookies
│   └── conversations/     # 对话记录
├── docs/                  # 文档
├── cli.py                 # 命令行工具
└── login_douyin_user.py   # 登录脚本
```

## 常见问题

### Q: 如何查看系统状态？

```bash
make health
```

### Q: 实例太多怎么办？

```bash
make stop-instances
```

### Q: 如何清理旧数据？

```bash
make cleanup
```

### Q: 如何添加新账号？

1. 登录新账号：`python3 login_douyin_user.py`
2. 重命名 profile：`python3 scripts/tools/auto_rename_profile.py`

### Q: 如何使用指定账号？

```bash
python3 cli.py chat 主播名 --account 账号名
```

### Q: 登录状态丢失怎么办？

重新登录：
```bash
python3 login_douyin_user.py
```

## 下一步

- 📖 阅读 [完整文档](README.md)
- 🏗️ 了解 [架构设计](docs/ARCHITECTURE.md)
- 📚 查看 [使用指南](docs/USAGE.md)
- 🔧 学习 [实例管理](docs/实例管理最佳实践.md)
- 👥 了解 [多账号管理](docs/多账号并发管理.md)

## 获取帮助

- 查看文档：`docs/` 目录
- 查看示例：`scripts/tests/` 目录
- 查看旧代码：`scripts/legacy/` 目录（仅供参考）

## 注意事项

1. ✅ 使用 `make` 命令更方便
2. ✅ 定期运行 `make health` 检查系统
3. ✅ 任务完成后会自动清理实例
4. ✅ 登录状态会自动保存和加载
5. ✅ 支持多个账号同时使用

🎉 现在你已经可以开始使用了！
