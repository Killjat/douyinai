# 使用文档

## 快速开始

### 1. 安装依赖

```bash
make install
# 或
pip3 install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
# PinchTab 配置
PINCHTAB_URL=http://localhost:9867
PINCHTAB_PROFILE=douyin_uploader
PINCHTAB_HEADLESS=false

# DeepSeek API（可选，用于 AI 功能）
DEEPSEEK_API_KEY=your_api_key_here
```

### 3. 登录抖音账号

```bash
make login
# 或
python3 login_douyin_user.py
```

按提示扫码登录，登录状态会保存在 `data/sessions/douyin_cookies.json`

### 4. 进入直播间并发送消息

```bash
# 使用 Makefile（推荐）
make chat

# 或直接使用 CLI
python3 cli.py chat 喜宝
python3 cli.py chat 喜宝 "你好主播"
```

## CLI 命令

### chat - 进入直播间并发送消息

```bash
python3 cli.py chat <主播名字> [消息]
```

**参数**:
- `主播名字` (必需): 要搜索的主播名字
- `消息` (可选): 要发送的消息，默认为 "hello 我是ai"

**示例**:
```bash
# 使用默认消息
python3 cli.py chat 喜宝

# 自定义消息
python3 cli.py chat 喜宝 "你好主播"
python3 cli.py chat 柳思思 "支持主播"
```

**流程**:
1. 连接到浏览器实例（复用已登录的实例）
2. 导航到抖音首页
3. 搜索主播名字
4. 查找直播间链接
5. 点击进入直播间
6. 发送消息
7. 截图保存

**输出**:
- 控制台显示详细的执行步骤
- 截图保存在 `data/screenshots/` 目录
  - `live_YYYYMMDD_HHMMSS.png` - 进入直播间后的截图
  - `sent_YYYYMMDD_HHMMSS.png` - 发送消息后的截图

## 编程接口

### 使用 LiveService

```python
from src.services import LiveService

# 创建服务
service = LiveService()

# 连接到浏览器
service.connect(profile_name="douyin_uploader", headless=False)

# 进入直播间并发送消息
success = service.enter_and_chat(
    keyword="喜宝",
    message="你好主播"
)

if success:
    print("✅ 成功")
else:
    print("❌ 失败")
```

### 使用 DouyinClient

```python
from src.core import PinchTabClient, DouyinClient

# 创建客户端
pinchtab = PinchTabClient()
pinchtab.connect(profile_name="douyin_uploader")

douyin = DouyinClient(pinchtab)

# 搜索直播间
douyin.search_live_room("喜宝")

# 查找链接
ref = douyin.find_live_room_link("喜宝")

# 进入直播间
if ref:
    douyin.enter_live_room(ref)
    
    # 发送消息
    douyin.send_message("你好主播")
```

### 使用 PinchTabClient

```python
from src.core import PinchTabClient

# 创建客户端
client = PinchTabClient()

# 连接
client.connect(profile_name="my_profile", headless=False)

# 导航
client.navigate("https://www.douyin.com/")

# 获取页面信息
page_data = client.get_page_text()
print(page_data.get("url"))

# 获取元素树
snapshot = client.get_snapshot()
nodes = snapshot.get("nodes", [])

# 点击元素
client.click("e123")

# 输入文本
client.type_text("e456", "hello")

# 按键
client.press_key("Enter")

# 截图
base64_image = client.screenshot(quality=80)
```

## 常见问题

### 1. 连接失败

**问题**: `❌ 连接失败`

**解决**:
- 确保 PinchTab 服务正在运行
- 检查 `PINCHTAB_URL` 配置是否正确
- 尝试重启 PinchTab 服务

### 2. 未找到直播间

**问题**: `⚠️ 未找到 'xxx' 的直播间`

**原因**:
- 主播不在线
- 搜索结果中没有直播间
- 主播名字拼写错误

**解决**:
- 确认主播正在直播
- 尝试使用完整的主播名字
- 检查搜索结果页面

### 3. 未找到输入框

**问题**: `⚠️ 未找到输入框`

**原因**:
- 直播间未完全加载
- 直播间不支持聊天
- 页面结构变化

**解决**:
- 增加等待时间
- 检查是否真的进入了直播间
- 查看截图确认页面状态

### 4. 登录状态失效

**问题**: 提示需要登录

**解决**:
```bash
# 重新登录
python3 login_douyin_user.py
```

## 数据目录

```
data/
├── screenshots/        # 截图
│   ├── live_*.png     # 进入直播间截图
│   └── sent_*.png     # 发送消息截图
├── sessions/          # 会话数据
│   └── douyin_cookies.json  # 登录状态
├── conversations/     # 对话记录
└── training/          # 训练数据
```

## 调试

### 启用详细日志

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 查看截图

```bash
# 查看最新的截图
ls -lt data/screenshots/ | head -5

# 打开截图
open data/screenshots/sent_*.png
```

### 检查实例状态

```bash
# 使用诊断工具
python3 diagnose.py
```

## 性能优化

### 1. 复用浏览器实例

默认情况下，系统会复用已有的 `douyin_uploader` 实例，避免重复创建。

### 2. 调整等待时间

如果网络较慢，可以增加等待时间：

```python
# 在 DouyinClient 中
self.pinchtab.navigate(url, wait_seconds=10)  # 增加到 10 秒
```

### 3. 使用 headless 模式

```bash
# 在 .env 中设置
PINCHTAB_HEADLESS=true
```

注意：headless 模式可能导致某些元素不可点击。

## 下一步

- 查看 [架构文档](ARCHITECTURE.md) 了解项目结构
- 查看 [开发文档](DEVELOPMENT.md) 了解如何扩展功能
- 运行测试：`make test`


## 视频上传

### upload - 上传单个视频

```bash
python3 cli.py upload <视频路径> [标题]
```

**参数**:
- `视频路径` (必需): 视频文件的路径
- `标题` (可选): 视频标题

**示例**:
```bash
# 上传视频（使用文件名作为标题）
python3 cli.py upload videos/test.mp4

# 上传视频并指定标题
python3 cli.py upload videos/test.mp4 "我的第一个视频"
```

**流程**:
1. 连接到浏览器实例
2. 导航到上传页面
3. 上传视频文件
4. 填写标题（如果提供）
5. 点击发布按钮
6. 完成

### batch-upload - 批量上传视频

```bash
python3 cli.py batch-upload <视频目录> [标题前缀]
```

**参数**:
- `视频目录` (必需): 包含视频文件的目录
- `标题前缀` (可选): 所有视频标题的前缀

**示例**:
```bash
# 批量上传（使用文件名作为标题）
python3 cli.py batch-upload videos/

# 批量上传并添加标题前缀
python3 cli.py batch-upload videos/ "每日分享-"
```

**流程**:
1. 扫描目录中的所有 .mp4 文件
2. 逐个上传视频
3. 每个视频之间等待 30 秒
4. 显示上传统计

## 编程接口 - 视频上传

### 使用 UploadService

```python
from pathlib import Path
from src.services import UploadService

# 创建服务
service = UploadService()

# 连接到浏览器
service.connect(profile_name="douyin_uploader", headless=False)

# 上传单个视频
video_path = Path("videos/test.mp4")
success = service.upload_video(
    video_path,
    title="我的视频标题",
    description="视频描述"
)

# 批量上传
video_dir = Path("videos")
stats = service.batch_upload(
    video_dir,
    title_prefix="每日分享-"
)

print(f"成功: {stats['success']}, 失败: {stats['failed']}")
```
