# PinchTab 文件上传能力深度研究

**研究时间：** 2026-03-19  
**研究目标：** 确定 PinchTab 的文件上传功能是否可用于抖音视频上传

---

## 1. 发现的 Upload 功能

### 1.1 CLI 命令
```bash
pinchtab upload <file-path> [flags]

Flags:
  -s, --selector string   CSS selector for file input
```

### 1.2 命令特点
- ✅ 存在专门的 upload 命令
- ✅ 支持 CSS 选择器定位文件输入元素
- ❓ 路径格式要求（相对/绝对）
- ❓ HTTP API 端点

---

## 2. 路径限制测试

### 2.1 已知限制
根据之前的测试，发现错误信息：
```
"invalid path: absolute paths not allowed"
```

这表明：
- ❌ 不支持绝对路径（如 `/Users/xxx/file.mp4`）
- ✅ 可能支持相对路径
- ❓ 相对于什么目录？

### 2.2 需要测试的路径格式
1. 相对路径：`videos/file.mp4`
2. 当前目录：`./videos/file.mp4`
3. 文件名only：`file.mp4`
4. 上级目录：`../videos/file.mp4`

---

## 3. HTTP API 探索

### 3.1 可能的端点
根据 PinchTab 的 API 设计模式，可能的端点：

```
POST /tabs/{tabId}/upload
POST /upload
POST /tabs/{tabId}/action (kind: upload)
POST /instances/{instanceId}/upload
```

### 3.2 参数格式（推测）
```json
{
  "paths": ["relative/path/to/file"],
  "selector": "input[type='file']"
}
```

或

```json
{
  "kind": "upload",
  "paths": ["relative/path/to/file"],
  "selector": "input[type='file']"
}
```

---

## 4. 实现原理分析

### 4.1 PinchTab 的技术栈
- **语言：** Go
- **浏览器控制：** Chrome DevTools Protocol (CDP)
- **架构：** HTTP Server → CDP → Chrome

### 4.2 文件上传的可能实现

#### 方案 A：使用 CDP 的 `DOM.setFileInputFiles`
```go
// 伪代码
func (t *Tab) UploadFile(filePath string, selector string) error {
    // 1. 查找文件输入元素
    nodeID := t.findElement(selector)
    
    // 2. 调用 CDP API
    t.cdpClient.DOM.SetFileInputFiles(ctx, &dom.SetFileInputFilesArgs{
        Files:  []string{filePath},
        NodeID: nodeID,
    })
}
```

**优势：**
- ✅ 绕过 JavaScript 安全限制
- ✅ 真实文件上传
- ✅ 与 Selenium 相同的原理

**限制：**
- ⚠️ 需要绝对路径或相对于 Chrome 进程的路径
- ⚠️ 路径解析可能有限制

#### 方案 B：使用 CDP 的 `Page.setFileInputFiles`
```go
// 另一个 CDP API
t.cdpClient.Page.SetFileInputFiles(ctx, &page.SetFileInputFilesArgs{
    Files: []string{filePath},
    ...
})
```

---

## 5. 工作目录问题

### 5.1 关键问题
如果 PinchTab 只支持相对路径，那么相对于哪个目录？

**可能的选项：**
1. PinchTab 服务器的启动目录
2. 用户的当前工作目录（`pwd`）
3. PinchTab 的配置目录（`~/.pinchtab/`）
4. Chrome 进程的工作目录

### 5.2 测试方法
```bash
# 在不同目录启动 PinchTab 服务器
cd /path/to/project
pinchtab server

# 然后测试相对路径上传
pinchtab upload videos/file.mp4 --selector "input[type='file']"
```

---

## 6. 与抖音上传的兼容性

### 6.1 抖音的文件上传特点
- 使用标准的 `<input type="file">` 元素
- 可能有 JavaScript 验证
- 需要真实的文件对象（不能是 base64）

### 6.2 PinchTab 的适配性
- ✅ 使用 CDP API，可以设置真实文件
- ✅ 绕过 JavaScript 限制
- ⚠️ 路径限制可能需要解决

---

## 7. 解决方案

### 方案 1：使用相对路径（最简单）
```python
# 在项目根目录运行
client.upload_video("videos/25_1773856711.mp4")

# PinchTab API 调用
response = requests.post(
    f"{PINCHTAB_URL}/tabs/{tab_id}/upload",
    json={
        "paths": ["videos/25_1773856711.mp4"],
        "selector": "input[type='file']"
    }
)
```

**优势：**
- 简单直接
- 不需要修改 PinchTab

**限制：**
- 需要确保工作目录正确
- 可能不够灵活

### 方案 2：符号链接（Workaround）
```bash
# 在 PinchTab 工作目录创建符号链接
ln -s /absolute/path/to/videos ./videos
```

**优势：**
- 绕过绝对路径限制
- 保持代码灵活性

**限制：**
- 需要额外设置
- 跨平台兼容性

### 方案 3：修改 PinchTab 源码（最彻底）
```go
// 修改路径验证逻辑
func (s *Server) handleUpload(w http.ResponseWriter, r *http.Request) {
    // 移除绝对路径限制
    // 或者添加配置选项允许绝对路径
}
```

**优势：**
- 完全控制
- 可以添加更多功能

**限制：**
- 需要维护 fork
- 需要重新编译

### 方案 4：混合方案（推荐）
```python
# 1. 检测路径类型
if os.path.isabs(file_path):
    # 2. 转换为相对路径
    rel_path = os.path.relpath(file_path, os.getcwd())
else:
    rel_path = file_path

# 3. 调用 PinchTab API
response = requests.post(
    f"{PINCHTAB_URL}/tabs/{tab_id}/upload",
    json={
        "paths": [rel_path],
        "selector": "input[type='file']"
    }
)
```

**优势：**
- 兼容性好
- 不需要修改 PinchTab
- 代码灵活

**限制：**
- 需要确保文件在工作目录下

---

## 8. 下一步行动

### 8.1 立即测试（优先级：高）
- [ ] 测试相对路径上传
- [ ] 确认工作目录
- [ ] 验证 HTTP API 端点
- [ ] 测试抖音页面兼容性

### 8.2 源码研究（优先级：中）
- [ ] 查找 PinchTab GitHub 仓库
- [ ] 阅读 upload 命令实现
- [ ] 了解路径验证逻辑
- [ ] 评估修改可行性

### 8.3 集成到项目（优先级：高）
- [ ] 更新 `douyin_client.py` 的 `upload_file` 方法
- [ ] 添加路径转换逻辑
- [ ] 测试完整上传流程
- [ ] 验证 DeepSeek 能否继续后续步骤

---

## 9. 关键发现总结

### ✅ 好消息
1. PinchTab 有专门的 upload 功能
2. 使用 CDP API，原理与 Selenium 相同
3. 可以绕过 JavaScript 安全限制
4. 适合抖音的文件上传场景

### ⚠️ 需要解决
1. 绝对路径限制
2. 工作目录确认
3. HTTP API 端点验证
4. 实际上传测试

### 💡 推荐方案
**使用相对路径 + 路径转换**
- 简单可行
- 不需要修改 PinchTab
- 兼容性好
- 可以立即实施

---

## 10. 测试计划

### 测试 1：CLI 命令测试
```bash
# 在项目根目录
cd /path/to/project

# 启动 PinchTab 服务器（如果未运行）
pinchtab server &

# 打开测试页面
pinchtab nav "data:text/html,<input type='file' id='f'>"

# 测试上传
pinchtab upload videos/25_1773856711.mp4 --selector "#f"

# 检查结果
pinchtab eval "document.getElementById('f').files[0].name"
```

### 测试 2：HTTP API 测试
```python
# 见 test_upload_quick.py
```

### 测试 3：抖音实战测试
```python
# 1. 导航到抖音上传页面
# 2. 使用 DeepSeek 找到文件输入元素
# 3. 调用 upload API
# 4. 验证上传成功
```

---

**创建时间：** 2026-03-19 03:30  
**状态：** 研究中  
**下次更新：** 完成测试后
