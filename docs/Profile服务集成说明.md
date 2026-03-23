# Profile 服务集成说明

## 概述

`ProfileService` 已集成到工程体系中，提供了完整的抖音账号 Profile 管理功能，支持通过 PinchTab 直接登录并保存账号状态。

## 功能特性

- ✅ 直接使用 PinchTab 进行登录（无需 Selenium）
- ✅ 自动提取账号昵称作为 Profile 名称
- ✅ 支持多账号管理
- ✅ Profile 列表查看
- ✅ Profile 删除功能
- ✅ 集成到 CLI 命令行工具

## 快速开始

### 1. 注册新账号 Profile

使用 CLI 命令：

```bash
python cli.py register
```

流程：
1. 自动创建临时 Profile
2. 弹出浏览器窗口
3. 打开抖音登录页
4. 用户扫码登录
5. 自动提取账号昵称
6. 重命名 Profile 为昵称
7. 保存登录状态

### 2. 查看所有 Profile

```bash
python cli.py profiles
```

输出示例：
```
============================================================
所有 Profile 列表
============================================================

共有 2 个 Profile:

1. cyberstroll跨境电商
   ID: prof_xxxxx
   大小: 125.3 MB
   创建时间: 2025-03-23 14:30:00

2. 张三
   ID: prof_yyyyy
   大小: 98.5 MB
   创建时间: 2025-03-23 15:20:00

============================================================
```

### 3. 删除 Profile

```bash
python cli.py delete-profile <Profile名称>
```

示例：
```bash
python cli.py delete-profile 张三
```

确认后删除指定 Profile。

## 使用已注册的 Profile

### 直播间互动

```bash
# 使用默认账号
python cli.py chat 喜宝

# 使用指定账号
python cli.py chat 喜宝 --account 张三
```

### 视频上传

```bash
# 使用默认账号
python cli.py upload videos/test.mp4

# 使用指定账号
python cli.py upload videos/test.mp4 --account 张三
```

### 批量上传

```bash
# 使用默认账号
python cli.py batch-upload videos/ "每日分享-"

# 使用指定账号
python cli.py batch-upload videos/ "每日分享-" --account 张三
```

### 账号管理

```bash
# 使用默认账号
python cli.py account '查看我的主页信息'

# 使用指定账号
python cli.py account '编辑个人简介为：AI自动化专家' --account 张三
```

## 代码使用

### 基本使用

```python
from src.services import ProfileService

# 创建服务
service = ProfileService()

# 注册新 Profile
result = service.register_douyin_profile()
if result["success"]:
    print(f"Profile: {result['profile_name']}")
    print(f"昵称: {result['nickname']}")

# 列出所有 Profile
profiles = service.list_profiles()
for profile in profiles["profiles"]:
    print(f"- {profile['name']}")

# 删除 Profile
service.delete_profile("张三")

# 使用 Profile 登录
client = service.login_with_profile("张三")
# 使用 client 进行后续操作...
```

### 集成到其他服务

```python
from src.services import LiveService, ProfileService

# 先注册账号
profile_service = ProfileService()
result = profile_service.register_douyin_profile()
profile_name = result["profile_name"]

# 使用新注册的账号进行直播互动
live_service = LiveService()
live_service.connect(profile_name=profile_name, headless=False)
live_service.enter_and_chat("喜宝", "你好主播")
```

## Profile 命名规则

Profile 名称基于抖音账号昵称自动生成，遵循以下规则：

1. 自动提取账号昵称
2. 移除特殊字符（保留中文、字母、数字、下划线、横线）
3. 限制长度在 30 字符以内
4. 如果同名 Profile 已存在，自动删除旧 Profile
5. 如果昵称无法提取，使用 `user_{timestamp}` 作为名称

## 目录结构

```
src/services/
├── __init__.py              # 导出 ProfileService
├── profile_service.py        # Profile 服务实现
├── live_service.py          # 直播间服务
├── upload_service.py         # 上传服务
└── account_service.py       # 账号管理服务

cli.py                       # 命令行入口（已集成 Profile 命令）
register_profile.py          # 独立注册脚本（向后兼容）
examples/
└── register_profile_example.py  # 使用示例
```

## API 参考

### ProfileService 类

#### `register_douyin_profile()` -> `dict[str, str | bool]`

注册新的抖音 Profile。

**返回：**
```python
{
    "success": True,
    "profile_name": "张三",
    "profile_id": "prof_xxxxx",
    "nickname": "张三",
    "message": "注册成功！Profile: 张三"
}
```

#### `list_profiles()` -> `dict[str, str | bool | int]`

列出所有 Profile。

**返回：**
```python
{
    "success": True,
    "profiles": [...],
    "count": 2
}
```

#### `delete_profile(profile_name: str)` -> `dict[str, str | bool]`

删除指定 Profile。

**返回：**
```python
{
    "success": True,
    "message": "已删除 Profile: 张三"
}
```

#### `login_with_profile(profile_name: str)` -> `PinchTabClient`

使用指定 Profile 登录。

**返回：** PinchTabClient 实例

## 注意事项

1. **PinchTab 服务：** 确保 PinchTab 服务运行在 `http://localhost:9867`
2. **浏览器窗口：** 注册时会弹出真实浏览器窗口，请勿关闭
3. **登录确认：** 扫码登录后请按 Enter 继续
4. **Profile 名称：** Profile 名称基于昵称生成，支持中文
5. **多账号：** 可以注册多个账号，通过 `--account` 参数切换使用

## 故障排查

### 问题：无法启动 PinchTab 实例

**解决方案：**
1. 检查 PinchTab 服务是否运行：`curl http://localhost:9867/instances`
2. 查看控制台日志
3. 尝试重启 PinchTab 服务

### 问题：登录验证失败

**解决方案：**
1. 确认已完成扫码登录
2. 检查网络连接
3. 尝试重新注册

### 问题：Profile 重命名失败

**解决方案：**
1. 检查同名 Profile 是否存在
2. 使用 `python cli.py profiles` 查看现有 Profile
3. 手动删除冲突 Profile 后重新注册

## 相关文档

- [CLI 使用说明](../README.md)
- [PinchTab 文档](PinchTab安装盘说明.md)
- [Profile 权限问题修复](../PROFILE_PERMISSION_FIX.md)
