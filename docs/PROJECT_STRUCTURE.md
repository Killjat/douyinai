# 项目结构说明

## 目录结构

```
ai-automation-platform/
├── src/                        # 工程化源代码
│   ├── core/                  # 核心模块
│   │   ├── __init__.py
│   │   ├── pinchtab_client.py  # PinchTab 浏览器客户端
│   │   └── douyin_client.py    # 抖音操作客户端
│   └── services/              # 业务服务层
│       ├── __init__.py
│       ├── live_service.py     # 直播间互动服务
│       ├── upload_service.py   # 视频上传服务
│       ├── account_service.py  # 账号管理服务
│       └── profile_service.py  # Profile 注册服务
│
├── scripts/                    # 脚本和工具
│   ├── tools/                 # 工具脚本
│   │   ├── check_health.py    # 健康检查
│   │   ├── stop_all_instances.py  # 停止实例
│   │   ├── cleanup_instances.py   # 清理实例
│   │   ├── cleanup_profiles.py    # 清理 profiles
│   │   ├── auto_rename_profile.py # 自动重命名
│   │   ├── rename_profile.py      # 手动重命名
│   │   └── delete_temp_profiles.py # 删除临时 profiles
│   ├── tests/                 # 测试脚本
│   │   ├── test_cleanup.py
│   │   ├── test_direct_enter.py
│   │   ├── test_enter_live.py
│   │   ├── test_find_live_url.py
│   │   ├── test_live_with_browser.py
│   │   └── test_search_interaction.py
│   ├── legacy/                # 旧代码和历史文档
│   │   ├── main.py
│   │   ├── douyin_client.py
│   │   ├── live_interaction.py
│   │   ├── live_browse.py
│   │   ├── live_simple.py
│   │   ├── debug_search_page.py
│   │   ├── report_generator.py
│   │   └── *.md              # 历史文档
│   └── README.md             # Scripts 目录说明
│
├── data/                      # 数据目录
│   ├── screenshots/          # 截图（.png）
│   ├── sessions/             # 会话数据
│   │   └── *_cookies.json   # Cookies 文件
│   ├── conversations/        # AI 对话记录（.json）
│   ├── reports/              # 报告
│   └── training/             # 训练数据
│
├── docs/                      # 文档
│   ├── ARCHITECTURE.md       # 架构说明
│   ├── USAGE.md             # 使用指南
│   ├── PROJECT_SUMMARY.md   # 项目总结
│   ├── INTEGRATION_SUMMARY.md # 集成总结
│   ├── 实例管理最佳实践.md    # 实例管理
│   ├── 多账号并发管理.md      # 多账号架构
│   ├── Profile数据说明.md    # Profile 数据
│   ├── 直播间互动使用说明.md  # 直播间功能
│   ├── 直播间互动成功报告.md  # 成功案例
│   ├── 进入直播间方法说明.md  # 方法说明
│   ├── 训练数据收集系统说明.md # 训练数据
│   ├── smart_click_integration.md # 智能点击
│   └── study/               # 学习笔记
│       ├── 01_pinchtab_api_capabilities.md
│       ├── 02_upload_capability_research.md
│       ├── 03_webpage_operation_capabilities.md
│       ├── 04_methodology_problem_solving.md
│       ├── 05_pinchtab_advanced_features.md
│       ├── 06_human_ai_collaboration_pattern.md
│       ├── 07_pinchtab_login_deep_dive.md
│       └── SUMMARY.md
│
├── tests/                     # 单元测试
│   └── test_live_service.py
│
├── videos/                    # 视频文件（用于测试上传）
│
├── .kiro/                     # Kiro 配置
│   ├── steering/             # 开发规则
│   └── specs/                # 功能规格
│
├── cli.py                     # 命令行工具（主入口）
├── login_douyin_user.py       # 登录脚本
├── config.py                  # 配置文件
├── requirements.txt           # Python 依赖
├── Makefile                   # Make 命令
├── .env                       # 环境变量
├── .gitignore                # Git 忽略规则
└── README.md                 # 项目说明
```

## 代码分类

### 工程化代码（生产使用）

这些是经过重构和优化的代码，应该在生产环境中使用：

1. **核心模块** (`src/core/`)
   - `pinchtab_client.py` - 浏览器控制客户端
   - `douyin_client.py` - 抖音操作客户端

2. **服务层** (`src/services/`)
   - `live_service.py` - 直播间互动服务（AI 驱动）
   - `upload_service.py` - 视频上传服务

3. **命令行工具**
   - `cli.py` - 统一的命令行入口
   - `login_douyin_user.py` - 登录工具

### 工具脚本（维护使用）

这些是系统维护和管理的工具脚本：

1. **健康检查**
   - `scripts/tools/check_health.py` - 检查系统状态

2. **实例管理**
   - `scripts/tools/stop_all_instances.py` - 停止所有实例
   - `scripts/tools/cleanup_instances.py` - 清理实例

3. **Profile 管理**
   - `scripts/tools/cleanup_profiles.py` - 清理 profiles
   - `scripts/tools/auto_rename_profile.py` - 自动重命名
   - `scripts/tools/rename_profile.py` - 手动重命名
   - `scripts/tools/delete_temp_profiles.py` - 删除临时 profiles

### 测试脚本（开发使用）

这些是开发过程中使用的测试脚本：

- `scripts/tests/test_*.py` - 各种功能测试

### 旧代码（仅供参考）

这些是项目早期的代码，已被新代码替代：

- `scripts/legacy/main.py` - 旧的主程序
- `scripts/legacy/douyin_client.py` - 旧的抖音客户端
- `scripts/legacy/live_*.py` - 旧的直播间脚本
- `scripts/legacy/*.md` - 历史文档

## 使用建议

### 日常使用

```bash
# 使用工程化代码
python3 cli.py chat 主播名
python3 cli.py upload video.mp4

# 或使用 make 命令
make chat
make upload
```

### 系统维护

```bash
# 检查系统健康
make health

# 停止所有实例
make stop-instances

# 清理系统
make cleanup
```

### 开发测试

```bash
# 运行测试脚本
python3 scripts/tests/test_enter_live.py

# 运行单元测试
make test
```

## 迁移指南

如果你还在使用旧代码，建议迁移到新的工程化代码：

### 旧方式（不推荐）

```bash
# 旧的直播间互动
python3 scripts/legacy/live_interaction.py

# 旧的主程序
python3 scripts/legacy/main.py
```

### 新方式（推荐）

```bash
# 新的直播间互动
python3 cli.py chat 主播名

# 或使用 make 命令
make chat
```

### 迁移优势

1. **模块化架构** - 代码结构清晰，易于维护
2. **自动清理** - 实例自动管理，避免资源泄漏
3. **多账号支持** - 支持多个抖音账号并发
4. **AI 驱动** - 使用 DeepSeek AI 智能决策
5. **完整文档** - 详细的使用和架构文档

## 文件命名规范

### Python 文件

- **模块文件**: `snake_case.py`（如 `pinchtab_client.py`）
- **测试文件**: `test_*.py`（如 `test_enter_live.py`）
- **工具脚本**: 描述性名称（如 `check_health.py`）

### 数据文件

- **截图**: `{prefix}_{timestamp}.png`（如 `live_20260321_210435.png`）
- **Cookies**: `{profile_name}_cookies.json`（如 `douyin_张三_cookies.json`）
- **对话记录**: `{type}_{timestamp}.json`（如 `live_20260321_210435.json`）

### 文档文件

- **英文文档**: `UPPERCASE.md`（如 `README.md`, `ARCHITECTURE.md`）
- **中文文档**: 描述性名称（如 `实例管理最佳实践.md`）

## 目录权限

### 需要写入权限的目录

- `data/` - 存储运行时数据
- `data/screenshots/` - 存储截图
- `data/sessions/` - 存储 cookies
- `data/conversations/` - 存储对话记录

### 只读目录

- `src/` - 源代码
- `docs/` - 文档
- `scripts/` - 脚本

## 清理建议

### 定期清理

```bash
# 每天
make health          # 检查健康状态

# 每周
make stop-instances  # 停止所有实例
make clean          # 清理临时文件

# 每月
make cleanup        # 清理实例和 profiles
```

### 手动清理

```bash
# 清理截图（保留最近 7 天）
find data/screenshots -name "*.png" -mtime +7 -delete

# 清理对话记录（保留最近 30 天）
find data/conversations -name "*.json" -mtime +30 -delete

# 清理缓存
rm -rf ~/.pinchtab/profiles/*/Default/Cache/*
```

## 总结

项目现在采用清晰的三层结构：

1. **工程化代码** (`src/`, `cli.py`) - 生产使用
2. **工具脚本** (`scripts/tools/`) - 维护使用
3. **测试和旧代码** (`scripts/tests/`, `scripts/legacy/`) - 开发参考

这样的结构使得：
- ✅ 代码职责清晰
- ✅ 易于维护和扩展
- ✅ 新人容易上手
- ✅ 生产和开发环境分离
