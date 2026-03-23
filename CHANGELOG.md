# 更新日志

## [2026-03-22] 新增 Profile 注册功能

### 新增

- 创建 `ProfileService` - Profile 注册和管理服务
  - 支持抖音扫码登录注册
  - 自动提取账号昵称（AI + 降级方案）
  - 自动重命名 Profile 为 `douyin_{昵称}`
  - 保存登录状态到 Profile
  - 列出所有 Profiles
- 添加 `register_profile.py` - 命令行注册工具
  - 交互式界面
  - 支持选择平台（抖音/GitHub/其他）
- 添加示例 `examples/register_profile_example.py`
- 创建文档 `docs/Profile注册功能说明.md`

### 改进

- 修复 `PinchTabClient.cleanup()` 方法
  - 使用正确的 API：POST `/instances/{id}/stop`
  - 添加 `__del__` 析构函数自动清理
- 改进 `PinchTabClient.connect()` 方法
  - 先检查并停止旧实例
  - 增加重试逻辑（最多3次）
  - 增加等待时间确保 cookies 加载
- 增强 `AccountService` 登录状态检查
  - 更严格的登录验证
  - 友好的错误提示
  - 引导用户使用登录助手

### 特性

- 🔐 **自动登录** - 扫码登录后永久保存状态
- 🤖 **AI 辅助** - 智能提取账号昵称
- 📛 **智能命名** - 根据昵称自动命名 Profile
- 🔄 **可扩展** - 支持添加更多平台
- 🧹 **自动清理** - 实例用完自动停止

### 使用示例

```bash
# 注册新的抖音 Profile
python3 register_profile.py

# 使用 API
from src.services.profile_service import ProfileService
service = ProfileService()
result = service.register_douyin_profile(headless=False)
```

## [2026-03-22] 新增账号管理功能

### 新增

- 创建 `AccountService` - 抖音账号管理服务
  - 查看主页信息（昵称、简介、关注数、粉丝数等）
  - 编辑个人资料（昵称、简介）
  - 查看关注列表
  - 查看粉丝数量
- 添加 `account` 命令到 CLI
  - `python3 cli.py account "<任务描述>"`
  - 支持 `--account` 参数指定账号
- 添加 `make account` 命令
- 创建文档 `docs/账号管理功能说明.md`

### 特性

- 🤖 **AI 驱动** - 使用 DeepSeek AI 智能分析页面并执行操作
- 🔒 **使用已有 Profile** - 不创建新 profile，使用现有账号
- 🧹 **自动清理** - 任务完成后自动关闭实例
- 📸 **全程记录** - 截图和对话历史完整保存
- 🎯 **自然语言** - 用自然语言描述任务即可

### 使用示例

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

### 文件变更

- 新增：`src/services/account_service.py` - 账号管理服务
- 新增：`docs/账号管理功能说明.md` - 功能文档
- 修改：`src/services/__init__.py` - 导出 AccountService
- 修改：`cli.py` - 添加 account 命令
- 修改：`Makefile` - 添加 make account
- 修改：`README.md` - 更新功能说明
- 修改：`QUICK_START.md` - 添加使用示例

---

## [2026-03-22] 项目结构重组

### 新增

- 创建 `scripts/` 目录，统一管理非工程化代码
  - `scripts/tools/` - 工具脚本（实例管理、Profile 管理）
  - `scripts/tests/` - 测试脚本
  - `scripts/legacy/` - 旧代码和历史文档
- 添加 `scripts/README.md` - Scripts 目录说明文档
- 添加 `docs/PROJECT_STRUCTURE.md` - 项目结构详细说明
- 添加 `CHANGELOG.md` - 更新日志

### 改进

- 更新 `README.md`
  - 添加完整的项目结构说明
  - 添加工具脚本使用说明
  - 更新开发计划（标记已完成的功能）
- 更新 `Makefile`
  - 添加 `make health` - 检查系统健康
  - 添加 `make stop-instances` - 停止所有实例
  - 添加 `make cleanup` - 清理实例和 profiles
  - 优化帮助信息分类显示

### 移动

将非工程化代码从根目录移动到 `scripts/` 目录：

**工具脚本** → `scripts/tools/`
- `check_health.py`
- `stop_all_instances.py`
- `cleanup_instances.py`
- `cleanup_profiles.py`
- `auto_rename_profile.py`
- `rename_profile.py`
- `delete_temp_profiles.py`

**测试脚本** → `scripts/tests/`
- `test_cleanup.py`
- `test_direct_enter.py`
- `test_enter_live.py`
- `test_find_live_url.py`
- `test_live_with_browser.py`
- `test_search_interaction.py`

**旧代码和文档** → `scripts/legacy/`
- `main.py`
- `douyin_client.py`
- `live_interaction.py`
- `live_browse.py`
- `live_simple.py`
- `debug_search_page.py`
- `report_generator.py`
- 历史分析文档（*.md）

### 删除

- 删除空的 `study/` 目录

### 影响

- ✅ 根目录更加清爽，只保留工程化代码
- ✅ 代码分类更加清晰，职责明确
- ✅ 新人更容易理解项目结构
- ✅ 维护和开发工作流程更加规范

### 迁移指南

如果你有脚本或文档引用了旧的文件路径，需要更新：

```bash
# 旧路径
python3 check_health.py
python3 stop_all_instances.py

# 新路径
python3 scripts/tools/check_health.py
python3 scripts/tools/stop_all_instances.py

# 或使用 make 命令（推荐）
make health
make stop-instances
```

---

## [2026-03-21] 多账号管理和实例清理

### 新增

- 实现多账号并发管理架构
- 添加实例自动清理机制
- 添加 Profile 管理工具
- 创建系统健康检查工具

### 改进

- Profile 命名规范化（以抖音账号昵称命名）
- 实例生命周期管理（任务完成后自动清理）
- Cookies 自动加载（新实例自动获得登录状态）

### 文档

- `docs/实例管理最佳实践.md`
- `docs/多账号并发管理.md`
- `docs/Profile数据说明.md`
- `docs/今日成果总结.md`

---

## [2026-03-20] AI 驱动的直播间互动

### 新增

- 实现 AI 驱动的直播间搜索和进入功能
- 添加智能点击功能（smart_click）
- 优化 AI 提示词，减少迭代次数

### 改进

- 从 15 轮迭代优化到 2-3 轮
- `find_live_room` 找到 URL 后自动导航
- 支持多种点击策略（JavaScript、滚动、href 导航）

### 文档

- `docs/直播间互动使用说明.md`
- `docs/直播间互动成功报告.md`
- `docs/进入直播间方法说明.md`
- `docs/smart_click_integration.md`

---

## [2026-03-19] 项目工程化改造

### 新增

- 创建三层架构：CLI Layer → Service Layer → Core Layer
- 实现模块化代码结构
- 添加命令行工具（cli.py）
- 添加配置管理（config.py、.env）

### 核心模块

- `src/core/pinchtab_client.py` - PinchTab 浏览器客户端
- `src/core/douyin_client.py` - 抖音操作客户端
- `src/services/live_service.py` - 直播间互动服务
- `src/services/upload_service.py` - 视频上传服务

### 文档

- `README.md` - 项目说明
- `docs/ARCHITECTURE.md` - 架构说明
- `docs/USAGE.md` - 使用指南
- `Makefile` - Make 命令
- `requirements.txt` - 依赖管理

---

## 版本说明

- 版本号格式：`[YYYY-MM-DD]`
- 每次重大更新创建新的版本记录
- 记录新增、改进、移动、删除、文档等变更
