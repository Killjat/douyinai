# 备忘录：抖音视频自动上传 - 文件上传问题调试

**日期：** 2026-03-19  
**状态：** 待继续调试  
**下一步：** 修改 PinchTab 源码，添加 CDP 文件上传能力

---

## 📌 项目目标

开发抖音视频自动发布工具：
- 登录抖音创作者平台
- 上传视频文件
- AI 生成标题
- 自动发布

---

## ✅ 已完成功能

### 1. 登录模块
- ✅ Selenium 自动登录（扫码/密码）
- ✅ 自动检测登录状态（URL 变化）
- ✅ 保存 Cookie 和完整浏览器指纹
- ✅ Cookie 成功迁移到 PinchTab
- ✅ 登录状态验证通过

### 2. DeepSeek + PinchTab 双向沟通架构
- ✅ DeepSeek 作为"大脑"分析页面
- ✅ PinchTab 作为"手"执行操作
- ✅ 完整对话历史保存（`data/conversations/`）
- ✅ 自动截图记录（`data/screenshots/`）
- ✅ DeepSeek 智能决策（尝试了多种上传方法）

### 3. 页面操作能力
- ✅ 导航到上传页面
- ✅ 获取 Accessibility Tree（可交互元素）
- ✅ 点击、输入、滚动等基础操作
- ✅ JavaScript 执行能力

---

## ❌ 当前问题：文件上传失败

### 问题描述
- DeepSeek 成功导航到上传页面
- 找到"选择文件"按钮
- 尝试使用 `upload_file` 操作
- **页面始终显示"未选择任何文件"**

### 尝试过的方法

#### 方法 1：JavaScript DataTransfer API
```javascript
const dataTransfer = new DataTransfer();
const file = new File([blob], 'video.mp4', {type: 'video/mp4'});
dataTransfer.items.add(file);
fileInput.files = dataTransfer.files;
fileInput.dispatchEvent(new Event('change'));
```
**结果：** ❌ 失败 - 浏览器安全限制阻止

#### 方法 2：Selenium sendKeys
```python
file_input.send_keys("/absolute/path/to/file.mp4")
```
**结果：** ⚠️ 部分成功 - Selenium 显示上传成功，但切换回 PinchTab 后状态丢失

#### 方法 3：多次点击 + 上传
- 点击"选择文件"按钮
- 立即执行 upload_file
- 等待页面更新
**结果：** ❌ 失败 - 页面无响应

---

## 🔍 技术分析：浏览器安全限制

### 核心问题
**浏览器禁止通过 JavaScript 设置 `<input type="file">` 的值**

**原因：**
- 防止恶意脚本窃取用户文件
- 如果允许，恶意网站可以：
  ```javascript
  fileInput.value = "C:/Users/username/passwords.txt";
  form.submit(); // 窃取文件
  ```

### 为什么 Selenium 可以工作

**Selenium 的特权：**
```
Selenium → WebDriver Protocol → Chrome DevTools Protocol (CDP)
                               → DOM.setFileInputFiles (特权 API)
```

- WebDriver 有**特殊权限**
- 可以调用 CDP 的 `DOM.setFileInputFiles` 方法
- 绕过 JavaScript 安全限制

### PinchTab 的限制

**当前能力：**
- ✅ 执行 JavaScript（`evaluate`）
- ✅ 页面导航、点击、输入
- ❌ **没有直接的 CDP API 暴露**

**为什么失败：**
- PinchTab 的 `evaluate` 只能执行普通 JavaScript
- 仍然受浏览器安全限制
- 无法访问 CDP 的特权 API

---

## 💡 解决方案：修改 PinchTab 源码

### 方案概述
**在 PinchTab 中添加 CDP 文件上传 API**

### 需要实现的功能

#### 1. 新增 API 端点
```
POST /tabs/{tabId}/upload-file
```

**请求体：**
```json
{
  "filePath": "/absolute/path/to/file.mp4",
  "selector": "input[type='file']"  // 可选
}
```

**响应：**
```json
{
  "success": true,
  "message": "File uploaded successfully"
}
```

#### 2. 后端实现（Go）

**核心逻辑：**
```go
// 在 PinchTab 源码中添加
func (t *Tab) UploadFile(filePath string, selector string) error {
    // 1. 查找文件输入元素
    nodeID, err := t.findFileInputNode(selector)
    if err != nil {
        return err
    }
    
    // 2. 调用 CDP API
    err = t.cdpClient.DOM.SetFileInputFiles(context.Background(), &dom.SetFileInputFilesArgs{
        Files:  []string{filePath},
        NodeID: nodeID,
    })
    
    return err
}
```

#### 3. 客户端调用（Python）

**修改后的 `douyin_client.py`：**
```python
elif action == "upload_file":
    file_path = params.get("file_path")
    abs_path = os.path.abspath(file_path)
    
    # 调用 PinchTab 的新 API
    response = self.pinchtab_session.post(
        f"{self.pinchtab_base_url}/tabs/{self.tab_id}/upload-file",
        json={
            "filePath": abs_path,
            "selector": "input[type='file']"
        }
    )
    
    if response.status_code == 200:
        print("✅ 文件上传成功")
        return {"success": True}
```

---

## 📂 相关文件

### 代码文件
- `main.py` - 主程序入口
- `douyin_client.py` - 核心客户端（Selenium + PinchTab + DeepSeek）
- `.env` - 环境变量（DeepSeek API Key）

### 数据文件
- `data/sessions/douyin_cookies.json` - 登录 Cookie 和浏览器指纹
- `data/conversations/upload_*.json` - 完整对话历史
- `data/screenshots/*.png` - 操作截图
- `videos/25_1773856711.mp4` - 测试视频

### 配置文件
- `.kiro/steering/规则制度.md` - 开发流程规范

---

## 🎯 明天的任务

### 1. 研究 PinchTab 源码
- [ ] Clone PinchTab 仓库：`git clone https://github.com/pinchtab/pinchtab.git`
- [ ] 找到 Tab 操作相关代码
- [ ] 了解现有的 CDP 调用方式
- [ ] 查看 API 路由定义

### 2. 实现文件上传 API
- [ ] 添加 `/tabs/{tabId}/upload-file` 端点
- [ ] 实现 `DOM.setFileInputFiles` 调用
- [ ] 处理错误情况（文件不存在、元素未找到等）
- [ ] 添加日志记录

### 3. 测试验证
- [ ] 编译修改后的 PinchTab
- [ ] 更新 `douyin_client.py` 调用新 API
- [ ] 运行完整流程测试
- [ ] 验证文件是否成功上传到抖音

### 4. 文档更新
- [ ] 记录 PinchTab 修改内容
- [ ] 更新项目 README
- [ ] 添加 API 使用示例

---

## 📚 参考资料

### Chrome DevTools Protocol
- **官方文档：** https://chromedevtools.github.io/devtools-protocol/tot/DOM/
- **关键 API：** `DOM.setFileInputFiles`
  ```javascript
  {
    "method": "DOM.setFileInputFiles",
    "params": {
      "files": ["/path/to/file.mp4"],
      "nodeId": 123
    }
  }
  ```

### PinchTab
- **GitHub：** https://github.com/pinchtab/pinchtab
- **文档：** https://pinchtab.com/docs
- **语言：** Go

### Selenium 文件上传
- **原理：** WebDriver → CDP → DOM.setFileInputFiles
- **Python 示例：** `element.send_keys("/path/to/file")`

---

## 💭 技术思考

### 为什么选择修改 PinchTab 而不是用 Selenium

**PinchTab 的优势：**
1. **隐蔽性更好** - 抖音很难检测 PinchTab 的行为
2. **Token 效率高** - Accessibility Tree 比截图省 5-13 倍 Token
3. **架构统一** - DeepSeek 只需要对接一个工具
4. **持久化会话** - Profile 管理更方便

**Selenium 的问题：**
1. **容易被检测** - `navigator.webdriver = true`
2. **需要频繁切换** - PinchTab ↔ Selenium 状态不同步
3. **资源消耗大** - 需要同时运行两个浏览器实例

### 长期价值

**这次修改的意义：**
- 不仅解决抖音上传问题
- 为 PinchTab 添加通用的文件上传能力
- 可以贡献回开源社区
- 其他需要文件上传的自动化场景都能受益

---

## 🔧 开发环境

### 当前环境
- **操作系统：** macOS
- **Python：** 3.14
- **PinchTab：** 已安装（通过 Homebrew）
- **Selenium：** 已安装
- **Chrome：** 146.0.0.0

### 需要安装的工具
- **Go：** 用于编译 PinchTab（如果还没安装）
  ```bash
  brew install go
  ```

---

## 📝 备注

### 对话历史分析
- DeepSeek 尝试了 **13+ 轮对话**
- 智能尝试了多种方法：
  - 点击按钮
  - JavaScript 注入
  - 拖放模拟
  - 导航到不同页面
- 最终识别出技术限制

### 系统架构亮点
```
┌─────────────────────────────────────────┐
│         DeepSeek (大脑)                  │
│  - 分析页面状态                          │
│  - 智能决策                              │
│  - 学习和适应                            │
└──────────────┬──────────────────────────┘
               │
               ▼
    ┌──────────────────────────┐
    │    PinchTab (手)          │
    │  - 页面操作                │
    │  - 隐蔽性强                │
    │  - Token 高效              │
    │  - [待添加] 文件上传       │  ← 明天的目标
    └──────────────────────────┘
```

---

## ✅ 成功标准

**明天调试成功的标志：**
1. PinchTab 成功调用 CDP API
2. 文件上传到抖音后，页面显示视频预览
3. DeepSeek 能继续后续步骤（填写标题、发布）
4. 整个流程无需手动干预

---

**创建时间：** 2026-03-19 02:30  
**创建者：** Kiro AI Assistant  
**下次更新：** 2026-03-20（调试完成后）
