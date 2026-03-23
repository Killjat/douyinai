# Profile 功能快速参考

## CLI 命令速查

### 账号管理

```bash
# 注册新账号
python cli.py register

# 查看所有账号
python cli.py profiles

# 删除账号
python cli.py delete-profile <名称>
```

### 直播间互动

```bash
# 使用默认账号
python cli.py chat <主播名字> [消息]

# 使用指定账号
python cli.py chat <主播名字> [消息] --account <账号名>
```

### 视频上传

```bash
# 使用默认账号
python cli.py upload <视频路径> [标题]

# 使用指定账号
python cli.py upload <视频路径> [标题] --account <账号名>

# 批量上传
python cli.py batch-upload <目录> [标题前缀] --account <账号名>
```

### 账号管理

```bash
# 使用默认账号
python cli.py account <任务描述>

# 使用指定账号
python cli.py account <任务描述> --account <账号名>
```

## 代码示例

### 注册账号

```python
from src.services import ProfileService

service = ProfileService()
result = service.register_douyin_profile()

if result["success"]:
    profile_name = result["profile_name"]
    print(f"注册成功: {profile_name}")
```

### 列出账号

```python
from src.services import ProfileService

service = ProfileService()
result = service.list_profiles()

for profile in result["profiles"]:
    print(f"- {profile['name']}")
```

### 使用账号

```python
from src.services import LiveService

service = LiveService()
service.connect(profile_name="张三", headless=False)
service.enter_and_chat("喜宝", "你好主播")
```

## Profile 命名规则

- 基于抖音账号昵称自动生成
- 支持中文、字母、数字、下划线、横线
- 长度限制在 30 字符以内
- 同名 Profile 会自动替换

## 常见问题

**Q: 如何切换账号？**
A: 使用 `--account` 参数指定 Profile 名称。

**Q: 如何查看已注册的账号？**
A: 运行 `python cli.py profiles`。

**Q: Profile 名称是什么？**
A: Profile 名称基于抖音账号昵称自动生成，如 "张三"、"cyberstroll跨境电商"。

**Q: 如何删除旧账号？**
A: 运行 `python cli.py delete-profile <名称>`。

## 相关文档

- [完整集成说明](Profile服务集成说明.md)
- [README](../README.md)
