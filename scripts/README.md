# Scripts 目录

这个目录包含了项目的各种脚本和工具，按功能分类。

## 目录结构

```
scripts/
├── tools/          # 工具脚本（实例管理、Profile 管理等）
├── tests/          # 测试脚本
└── legacy/         # 旧代码和历史文档
```

## tools/ - 工具脚本

这些是日常维护和管理系统的工具脚本。

### 健康检查

- **check_health.py** - 检查系统健康状态
  ```bash
  python3 scripts/tools/check_health.py
  ```
  检查实例和 profile 数量，监控系统资源使用情况。

### 实例管理

- **stop_all_instances.py** - 停止所有运行中的实例
  ```bash
  python3 scripts/tools/stop_all_instances.py
  ```

- **cleanup_instances.py** - 清理实例（交互式）
  ```bash
  python3 scripts/tools/cleanup_instances.py
  ```

### Profile 管理

- **cleanup_profiles.py** - 清理 profiles（交互式）
  ```bash
  python3 scripts/tools/cleanup_profiles.py
  ```

- **auto_rename_profile.py** - 自动重命名 profile（根据抖音账号名）
  ```bash
  python3 scripts/tools/auto_rename_profile.py
  ```

- **rename_profile.py** - 手动重命名 profile
  ```bash
  python3 scripts/tools/rename_profile.py <新名字>
  ```

- **delete_temp_profiles.py** - 删除临时 profiles
  ```bash
  python3 scripts/tools/delete_temp_profiles.py
  ```

## tests/ - 测试脚本

这些是开发过程中使用的测试脚本，用于验证功能。

- **test_cleanup.py** - 测试清理功能
- **test_direct_enter.py** - 测试直接进入直播间
- **test_enter_live.py** - 测试进入直播间流程
- **test_find_live_url.py** - 测试查找直播间 URL
- **test_live_with_browser.py** - 测试浏览器直播功能
- **test_search_interaction.py** - 测试搜索交互

## legacy/ - 旧代码

这些是项目早期的代码和文档，已被新的工程化代码替代，保留作为参考。

- **report_generator.py** - 旧的报告生成器
- **今日核心问题总结.md** - 历史问题总结
- **问题分析_*.md** - 历史问题分析文档
- **项目总结和下一步.md** - 历史项目总结
- **用户报告说明.md** - 历史用户报告说明

## 使用建议

### 日常维护

```bash
# 每天检查一次系统健康
python3 scripts/tools/check_health.py

# 如果实例过多，停止所有实例
python3 scripts/tools/stop_all_instances.py

# 如果 profile 过多，清理 profiles
python3 scripts/tools/cleanup_profiles.py
```

### 开发测试

```bash
# 运行测试脚本验证功能
python3 scripts/tests/test_enter_live.py
```

### 迁移到工程化代码

如果你还在使用 legacy 目录中的旧代码，建议迁移到新的工程化代码：

```bash
# 旧方式（不推荐）
python3 scripts/legacy/main.py

# 新方式（推荐）
python3 cli.py chat 主播名
```

## 注意事项

1. **工具脚本**可以直接运行，不需要修改
2. **测试脚本**可能需要根据实际情况调整参数
3. **旧代码**仅供参考，不建议在生产环境使用
