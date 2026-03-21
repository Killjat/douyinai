# Profile 数据说明

## Profile 是什么？

Profile 是 PinchTab 为每个浏览器实例创建的独立用户数据目录，类似于 Chrome 的用户配置文件。它保存了浏览器的所有状态和数据，使得每次创建新实例时都能恢复之前的登录状态和浏览数据。

## 存储位置

```
~/.pinchtab/profiles/
├── prof_b6a4da6c/          # douyin_cyberstroll跨境电商 (1372.8 MB)
├── prof_37a8eec1/          # default (404.5 MB)
└── ...
```

每个 profile 使用唯一的 ID 作为目录名（如 `prof_b6a4da6c`），而不是直接使用 profile 名称。

## Profile 保存的数据

### 1. 🍪 Cookies（最重要）

**文件**：`Default/Cookies`（68 KB）

**内容**：
- 登录状态（session cookies）
- 用户认证信息
- 网站偏好设置
- 追踪数据

**作用**：
- 保持抖音登录状态
- 无需每次手动登录
- 自动恢复用户身份

**示例**：
```
抖音 cookies:
- sessionid: xxx
- uid: xxx
- passport_csrf_token: xxx
```

### 2. 📜 浏览历史

**文件**：`Default/History`（320 KB）

**内容**：
- 访问过的网页 URL
- 访问时间
- 页面标题
- 访问次数

**作用**：
- 记录浏览轨迹
- 自动完成 URL
- 历史记录查询

### 3. 💾 本地存储

**目录**：`Default/Local Storage/`

**内容**：
- localStorage 数据
- sessionStorage 数据
- 网站本地缓存

**作用**：
- 保存网站设置
- 缓存用户数据
- 离线数据存储

### 4. 🗄️ IndexedDB

**目录**：`Default/IndexedDB/`

**内容**：
- 结构化数据库
- 大量数据存储
- 离线应用数据

**作用**：
- 复杂数据存储
- 离线功能支持
- 应用状态保存

### 5. 🔐 登录凭证

**文件**：`Default/Login Data`（40 KB）

**内容**：
- 保存的密码（加密）
- 自动填充数据
- 登录表单信息

**作用**：
- 自动填充密码
- 快速登录
- 凭证管理

### 6. 🖼️ 缓存数据

**目录**：
- `Default/Cache/`
- `Default/Code Cache/`
- `Default/GPUCache/`

**内容**：
- 图片缓存
- JavaScript 缓存
- CSS 缓存
- 字体缓存

**作用**：
- 加快页面加载
- 减少网络请求
- 提升性能

### 7. ⭐ 收藏夹

**文件**：`Default/Favicons`（92 KB）

**内容**：
- 网站图标
- 收藏夹数据
- 书签信息

### 8. 📝 表单数据

**文件**：`Default/Account Web Data`（76 KB）

**内容**：
- 自动填充数据
- 表单历史
- 地址信息
- 信用卡信息（加密）

### 9. 🔔 通知和权限

**文件**：`Default/Preferences`

**内容**：
- 网站权限设置
- 通知偏好
- 地理位置权限
- 摄像头/麦克风权限

### 10. 📊 浏览器状态

**文件**：`Local State`（9.3 KB）

**内容**：
- 浏览器配置
- 扩展状态
- 全局设置
- 窗口位置

## 数据大小分析

### douyin_cyberstroll跨境电商 Profile（1372.8 MB）

```
总大小: 1372.8 MB

主要组成:
├── Cache/                ~800 MB   (图片、视频缓存)
├── Code Cache/           ~200 MB   (JavaScript 缓存)
├── IndexedDB/            ~150 MB   (应用数据)
├── Local Storage/        ~100 MB   (本地存储)
├── History               ~320 KB   (浏览历史)
├── Cookies               ~68 KB    (登录状态)
└── 其他                   ~122 MB   (各种数据)
```

### 为什么这么大？

1. **视频缓存**：抖音视频预加载和缓存
2. **图片缓存**：直播间封面、用户头像等
3. **JavaScript 缓存**：抖音前端代码
4. **应用数据**：直播间数据、用户信息等

## 数据的重要性

### 🔴 关键数据（不能删除）

1. **Cookies**
   - 保存登录状态
   - 删除后需要重新登录

2. **Local Storage**
   - 应用配置
   - 用户设置

3. **IndexedDB**
   - 应用数据
   - 离线功能

### 🟡 可选数据（可以清理）

1. **Cache**
   - 图片、视频缓存
   - 删除后会重新下载

2. **History**
   - 浏览历史
   - 删除不影响功能

3. **Download Service**
   - 下载记录
   - 可以清理

## 数据持久化的好处

### ✅ 优点

1. **无需重复登录**
   - Cookies 保存登录状态
   - 自动恢复用户身份

2. **加快访问速度**
   - 缓存减少网络请求
   - 提升页面加载速度

3. **保持用户设置**
   - 偏好设置持久化
   - 自动填充数据

4. **支持离线功能**
   - IndexedDB 存储数据
   - 部分功能离线可用

### ⚠️ 注意事项

1. **占用磁盘空间**
   - 每个 profile 约 1-2 GB
   - 需要定期清理缓存

2. **数据安全**
   - Cookies 包含敏感信息
   - 需要保护 profile 目录

3. **数据同步**
   - Profile 不会自动同步
   - 需要手动备份

## 如何管理 Profile 数据

### 查看 Profile 信息

```bash
# 查看所有 profiles
curl http://localhost:9867/profiles | python3 -m json.tool

# 查看 profile 路径和大小
python3 check_health.py
```

### 清理缓存（保留登录状态）

```bash
# 手动清理缓存目录
rm -rf ~/.pinchtab/profiles/prof_xxx/Default/Cache/*
rm -rf ~/.pinchtab/profiles/prof_xxx/Default/Code\ Cache/*
rm -rf ~/.pinchtab/profiles/prof_xxx/Default/GPUCache/*

# 可以节省 ~1 GB 空间
```

### 备份 Profile

```bash
# 备份整个 profile
tar -czf douyin_profile_backup.tar.gz ~/.pinchtab/profiles/prof_b6a4da6c/

# 只备份关键数据（Cookies + Local Storage）
tar -czf douyin_cookies_backup.tar.gz \
  ~/.pinchtab/profiles/prof_b6a4da6c/Default/Cookies \
  ~/.pinchtab/profiles/prof_b6a4da6c/Default/Local\ Storage/
```

### 恢复 Profile

```bash
# 恢复整个 profile
tar -xzf douyin_profile_backup.tar.gz -C ~/

# 恢复后重启 PinchTab
```

### 删除 Profile

```bash
# 通过 API 删除
curl -X DELETE http://localhost:9867/profiles/prof_xxx

# 或使用脚本
python3 cleanup_profiles.py
```

## 多账号场景

### 每个账号独立 Profile

```
~/.pinchtab/profiles/
├── prof_xxx/  # douyin_账号A (1.2 GB)
│   └── Default/
│       ├── Cookies        # 账号A的登录状态
│       ├── History        # 账号A的浏览历史
│       └── Local Storage  # 账号A的设置
│
├── prof_yyy/  # douyin_账号B (1.5 GB)
│   └── Default/
│       ├── Cookies        # 账号B的登录状态
│       ├── History        # 账号B的浏览历史
│       └── Local Storage  # 账号B的设置
│
└── prof_zzz/  # douyin_账号C (1.3 GB)
    └── Default/
        ├── Cookies        # 账号C的登录状态
        ├── History        # 账号C的浏览历史
        └── Local Storage  # 账号C的设置
```

### 优势

- ✅ 每个账号独立登录状态
- ✅ 数据完全隔离
- ✅ 不会互相干扰
- ✅ 可以同时运行多个账号

### 注意

- ⚠️ 每个 profile 占用 1-2 GB
- ⚠️ 10 个账号需要 10-20 GB 空间
- ⚠️ 需要定期清理缓存

## 最佳实践

### ✅ 推荐

1. **为每个抖音账号创建独立 Profile**
   ```python
   profile_name = "douyin_账号A"
   ```

2. **定期清理缓存（保留 Cookies）**
   ```bash
   # 每周清理一次
   rm -rf ~/.pinchtab/profiles/*/Default/Cache/*
   ```

3. **备份关键数据**
   ```bash
   # 备份 Cookies 和 Local Storage
   tar -czf backup.tar.gz ~/.pinchtab/profiles/*/Default/Cookies
   ```

4. **监控磁盘空间**
   ```bash
   python3 check_health.py
   ```

### ❌ 避免

1. **不要删除 Cookies**
   - 会丢失登录状态
   - 需要重新登录

2. **不要共享 Profile**
   - 多个账号不要用同一个 profile
   - 会导致登录状态混乱

3. **不要手动修改数据**
   - 可能导致数据损坏
   - 使用 API 操作

## 总结

**Profile 保存的核心数据：**
1. 🍪 **Cookies**（登录状态）- 最重要
2. 💾 **Local Storage**（应用数据）
3. 🗄️ **IndexedDB**（结构化数据）
4. 📜 **History**（浏览历史）
5. 🖼️ **Cache**（缓存数据）- 可清理

**关键点：**
- Profile 是持久化的，实例是临时的
- Cookies 保存登录状态，无需重复登录
- 每个账号应该有独立的 Profile
- 定期清理缓存可以节省空间
- 备份 Cookies 可以快速恢复登录状态

🎯 **记住**：Profile 就像你的"浏览器账户"，保存了所有的登录信息和浏览数据，让你每次使用时都能自动恢复到之前的状态！
