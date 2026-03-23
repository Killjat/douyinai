# Profile 注册功能说明

## 概述

Profile 注册功能允许用户通过扫码登录等方式创建新的浏览器 Profile，并自动保存登录状态。

## 支持的平台

- ✅ 抖音（扫码登录）
- 🚧 GitHub（即将支持）
- 🚧 其他平台（即将支持）

## 功能特点

1. **自动命名**：根据账号昵称自动命名 Profile（如 `douyin_张三`）
2. **登录状态保存**：登录后的 cookies 自动保存到 Profile
3. **AI 辅助**：使用 DeepSeek AI 智能提取账号昵称
4. **可视化操作**：打开浏览器窗口，用户可以看到登录过程

## 使用方法

### 方法 1：使用命令行工具

```bash
python3 register_profile.py
```

按照提示选择平台并完成登录。

### 方法 2：使用 Python API

```python
from src.services.profile_service import ProfileService

# 创建服务
service = ProfileService()

# 注册抖音 Profile
result = service.register_douyin_profile(headless=False)

if result["success"]:
    print(f"Profile 名称: {result['profile_name']}")
    print(f"抖音昵称: {result['nickname']}")
```

## 注册流程

### 抖音 Profile 注册流程

1. **创建临时实例**
   - 使用临时名称创建 Profile（如 `temp_douyin_1234567890`）
   - 启动浏览器实例

2. **打开登录页**
   - 自动导航到 `https://www.douyin.com/`
   - 等待页面加载

3. **用户登录**
   - 用户在浏览器中点击"登录"按钮
   - 使用抖音 APP 扫码登录
   - 登录成功后按 Enter 继续

4. **验证登录**
   - 导航到个人主页 `https://www.douyin.com/user/self`
   - 检查是否有登录状态

5. **提取昵称**
   - 使用 AI 从页面文本中提取账号昵称
   - 降级方案：从页面快照中查找昵称节点

6. **重命名 Profile**
   - 停止实例
   - 将 Profile 重命名为 `douyin_{昵称}`
   - 保存登录状态

## 配置

### 环境变量

```bash
# DeepSeek API Key（可选，用于 AI 提取昵称）
export DEEPSEEK_API_KEY=sk-xxxxx
```

如果不配置 API Key，会使用降级方案提取昵称。

## API 参考

### ProfileService

#### `__init__(pinchtab_url, deepseek_api_key)`

创建 Profile 服务实例。

**参数：**
- `pinchtab_url` (str): PinchTab 服务地址，默认 `http://localhost:9867`
- `deepseek_api_key` (str, optional): DeepSeek API Key

#### `register_douyin_profile(headless)`

注册抖音 Profile。

**参数：**
- `headless` (bool): 是否无头模式，默认 `False`（注册时建议使用 `False`）

**返回：**
```python
{
    "success": bool,
    "profile_name": str,  # Profile 名称
    "nickname": str,      # 抖音昵称
    "message": str        # 消息
}
```

#### `list_profiles()`

列出所有 Profiles。

**返回：**
```python
{
    "success": bool,
    "profiles": list,  # Profile 列表
    "count": int       # Profile 数量
}
```

## 示例

### 完整示例

```python
#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

from src.services.profile_service import ProfileService
from src.core.pinchtab_client import PinchTabClient

# 1. 注册新 Profile
service = ProfileService()
result = service.register_douyin_profile(headless=False)

if result["success"]:
    profile_name = result["profile_name"]
    print(f"✅ 注册成功: {profile_name}")
    
    # 2. 使用新 Profile 创建实例
    client = PinchTabClient()
    client.connect(profile_name=profile_name, headless=False)
    
    # 3. 访问抖音（自动登录）
    client.navigate("https://www.douyin.com/user/self")
    
    # 4. 执行操作...
    
    # 5. 清理
    client.cleanup()
else:
    print(f"❌ 注册失败: {result['message']}")
```

## 注意事项

1. **首次注册**：建议使用 `headless=False`，可以看到登录过程
2. **昵称提取**：如果 AI 提取失败，会使用降级方案，可能不够准确
3. **Profile 命名**：如果昵称包含特殊字符，会被自动过滤
4. **登录状态**：登录后的 cookies 会保存在 Profile 中，下次使用时自动登录
5. **重复注册**：如果 Profile 名称已存在，会使用临时名称

## 故障排除

### 问题：无法提取昵称

**原因：**
- 页面加载不完整
- AI API 调用失败
- 页面结构变化

**解决方法：**
1. 增加等待时间
2. 检查 DeepSeek API Key 是否正确
3. 手动指定昵称（功能待开发）

### 问题：登录状态未保存

**原因：**
- Profile 重命名失败
- 实例未正确停止

**解决方法：**
1. 检查 PinchTab 服务状态
2. 手动重命名 Profile
3. 重新注册

### 问题：Profile 名称冲突

**原因：**
- 已存在同名 Profile

**解决方法：**
1. 删除旧 Profile
2. 使用临时名称（自动处理）

## 未来计划

- [ ] 支持 GitHub 登录
- [ ] 支持更多平台（Twitter、Facebook 等）
- [ ] 支持手动指定 Profile 名称
- [ ] 支持批量注册
- [ ] 支持 Profile 导入/导出
- [ ] 支持 Profile 备份/恢复
