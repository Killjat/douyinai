# PinchTab API 能力研究报告

**研究时间：** 2026-03-19  
**PinchTab 版本：** 0.8.1  
**研究目标：** 全面了解 PinchTab 的 API 端点和能力

---

## 1. 基本信息

### 1.1 技术栈
- **语言：** Go
- **大小：** 12MB 独立二进制文件
- **架构：** HTTP Server + Chrome DevTools Protocol (CDP)
- **许可：** MIT License

### 1.2 安装位置
```bash
# Node.js 包装器
/usr/local/bin/pinchtab

# 实际 Go 二进制文件
~/.pinchtab/bin/pinchtab
~/.pinchtab/bin/0.8.1/pinchtab-darwin-arm64
```

### 1.3 服务信息
- **默认端口：** 9867
- **健康检查：** `GET /health`
- **当前状态：** 运行中（2个实例）

---

## 2. 核心 API 端点

### 2.1 只读操作（GET）

| 端点 | 功能 | 说明 |
|------|------|------|
| `/health` | 健康检查 | 返回服务状态、版本、运行时间 |
| `/instances` | 实例列表 | 列出所有浏览器实例 |
| `/tabs/{tabId}/text` | 提取文本 | 支持 readable 和 raw 模式 |
| `/tabs/{tabId}/snapshot` | 可访问性树 | 返回结构化的可交互元素 |
| `/tabs/{tabId}/screenshot` | 截图 | JPEG 格式，可控制质量 |
| `/tabs/{tabId}/pdf` | 导出 PDF | 完整页面导出 |
| `/tabs/{tabId}/find` | 查找元素 | 通过文本或选择器查找 |

### 2.2 写操作（POST）

| 端点 | 功能 | 说明 |
|------|------|------|
| `/instances/launch` | 启动实例 | 创建新的浏览器实例 |
| `/tabs/{tabId}/navigate` | 导航 | 跳转到指定 URL |
| `/tabs/{tabId}/action` | 执行操作 | click, type, fill, press, hover, select, scroll |
| `/tabs/{tabId}/action` (evaluate) | 执行 JS | 运行任意 JavaScript 代码 |
| `/tabs/{tabId}/cookies` | 设置 Cookie | 批量注入 Cookie |

---

## 3. 文件上传能力

### 3.1 CLI 命令
```bash
pinchtab upload <file-path> [flags]

Flags:
  -s, --selector string   CSS selector for file input
```

### 3.2 HTTP API（推测）
```
POST /tabs/{tabId}/upload
或
POST /upload
```

**参数格式（待验证）：**
```json
{
  "paths": ["/path/to/file"],
  "selector": "input[type='file']"
}
```

### 3.3 已知限制
- ❌ 不支持绝对路径（测试发现：`"invalid path: absolute paths not allowed"`）
- ✅ 可能支持相对路径
- ❓ 工作目录是什么？

---

## 4. 特色功能

### 4.1 Accessibility Tree（核心优势）
- 结构化的可交互元素树
- 稳定的引用（e0, e1, e2...）
- 无需坐标猜测
- **Token 效率：** 比截图省 5-13 倍

### 4.2 隐蔽性（Stealth Mode）
- 修补 `navigator.webdriver`
- 伪造 User-Agent
- 隐藏自动化标志
- **通过主流机器人检测**

### 4.3 持久化会话
- Cookie 和认证状态保存
- 标签页在重启后恢复
- Profile 管理（多用户隔离）

### 4.4 多实例管理
- 同时运行多个浏览器实例
- 每个实例独立端口
- 支持 headless 和 headed 模式

---

## 5. 与其他工具对比

| 特性 | PinchTab | Selenium | Playwright |
|------|----------|----------|------------|
| 大小 | 12MB | ~100MB+ | ~200MB+ |
| 安装 | 单个二进制 | 多个依赖 | npm 包 + 浏览器 |
| API | HTTP REST | WebDriver | Node.js API |
| 隐蔽性 | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| Token 效率 | ⭐⭐⭐⭐⭐ | ⭐ | ⭐⭐ |
| AI 友好 | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |

---

## 6. 架构设计

```
┌─────────────────────────────────────────┐
│         任何客户端（Python/JS/Curl）      │
└──────────────┬──────────────────────────┘
               │ HTTP REST API
               ▼
    ┌──────────────────────────┐
    │    PinchTab Server        │
    │    (Go, 12MB)             │
    └──────────┬───────────────┘
               │ Chrome DevTools Protocol
               ▼
    ┌──────────────────────────┐
    │    Chrome Browser         │
    │    (真实浏览器实例)        │
    └──────────────────────────┘
```

---

## 7. 安全考虑

### 7.1 认证
- 环境变量：`PINCHTAB_TOKEN`
- 未设置时任何客户端都可以控制浏览器
- **建议：** 生产环境必须设置 Token

### 7.2 数据存储
- `~/.pinchtab/` - 配置和 Profile
- 包含登录会话、Cookie、浏览器状态
- **敏感数据，需要保护**

### 7.3 风险
- 代理可以完全控制已登录的浏览器
- 可以访问所有已登录的账户
- 可以窃取数据
- **建议：** 先用低风险账户测试

---

## 8. 下一步研究方向

### 8.1 文件上传 API 测试
- [ ] 测试相对路径上传
- [ ] 测试工作目录设置
- [ ] 查看源码确认实现方式
- [ ] 测试 HTTP API 端点

### 8.2 CDP 能力探索
- [ ] PinchTab 是否暴露原始 CDP API
- [ ] 能否直接调用 `DOM.setFileInputFiles`
- [ ] 是否可以扩展 API

### 8.3 源码分析
- [ ] 下载 PinchTab 源码（如果开源）
- [ ] 分析 upload 命令实现
- [ ] 了解 CDP 调用方式
- [ ] 评估修改可行性

---

## 9. 关键发现

### ✅ 优势
1. **极致轻量：** 12MB 单文件，无依赖
2. **AI 优化：** Accessibility Tree 设计专为 AI 代理优化
3. **隐蔽性强：** 通过主流反爬检测
4. **Token 高效：** 比截图方案省 5-13 倍成本
5. **框架无关：** 任何语言都可以通过 HTTP 调用

### ⚠️ 限制
1. **文件上传：** 路径限制（不支持绝对路径）
2. **文档不足：** HTTP API 文档不完整
3. **CDP 暴露：** 不清楚是否可以直接调用 CDP

### 💡 适用场景
- AI 代理浏览器自动化
- 社交媒体自动化
- 网页数据采集
- 自动化测试
- RPA 流程自动化

---

**创建时间：** 2026-03-19 03:00  
**下次更新：** 完成文件上传测试后
