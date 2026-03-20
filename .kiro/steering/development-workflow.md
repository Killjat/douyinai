---
inclusion: auto
---

# 开发工作流程 - 强制执行规范

## 核心原则

**每写一个功能，必须立即运行验证，确认可用后才能继续下一个功能。**

## 标准流程

### 1. 写代码
- 实现一个小的、独立的功能点
- 代码量控制在可快速验证的范围内

### 2. 立即运行
- 写完代码后，第一件事就是运行
- 不要等到写完多个功能再测试
- 不要假设代码能工作

### 3. 发现问题
- 仔细查看运行输出
- 记录所有错误和警告
- 不要忽略任何异常

### 4. 修复问题
- 针对发现的问题立即修复
- 一次只修复一个问题
- 修复后立即验证

### 5. 再次运行
- 确认问题已解决
- 验证功能完全可用
- 检查是否引入新问题

### 6. 确认可用
- 功能正常工作
- 没有错误和警告
- 输出符合预期

### 7. 下一个功能
- 只有当前功能完全可用后，才开始下一个
- 重复步骤 1-6

## 常见低级错误及预防

### 错误 1: 忘记导入必要的库
```python
# ❌ 错误
import os
api_key = os.getenv("KEY")

# ✅ 正确
import os
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("KEY")
```

**预防**: 写完导入语句后，立即运行 `python3 file.py` 检查导入错误

### 错误 2: 路径问题
```python
# ❌ 错误 - 假设路径存在
with open("config.json") as f:
    ...

# ✅ 正确 - 验证路径
from pathlib import Path
config_file = Path("config.json")
if not config_file.exists():
    raise FileNotFoundError(f"{config_file} 不存在")
```

**预防**: 涉及文件操作时，先运行检查文件是否存在

### 错误 3: 环境变量未加载
```python
# ❌ 错误 - 直接使用
api_key = os.getenv("API_KEY")

# ✅ 正确 - 先加载再验证
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("API_KEY")
if not api_key:
    raise ValueError("API_KEY 未设置")
```

**预防**: 写完环境变量读取后，立即打印验证

### 错误 4: 函数参数错误
```python
# ❌ 错误 - 参数名不匹配
client = SomeClient(api_key=key, mode="headed")

# ✅ 正确 - 先查看函数签名
# 运行: python3 -c "from module import SomeClient; help(SomeClient.__init__)"
```

**预防**: 调用新函数前，先查看文档或运行 help()

## 运行验证检查清单

每次写完代码后，按此清单验证：

- [ ] 代码可以导入（没有 ImportError）
- [ ] 环境变量正确加载
- [ ] 文件路径存在且可访问
- [ ] 函数参数正确
- [ ] API 调用成功
- [ ] 输出符合预期
- [ ] 没有警告或错误

## 示例：正确的开发流程

### 场景：创建一个新的主程序

```bash
# 步骤 1: 创建最小可运行版本
cat > main.py << 'EOF'
#!/usr/bin/env python3
print("Hello, World!")
EOF

# 步骤 2: 立即运行
python3 main.py
# 输出: Hello, World!
# ✅ 可运行

# 步骤 3: 添加环境变量加载
cat > main.py << 'EOF'
#!/usr/bin/env python3
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("API_KEY")
print(f"API Key: {api_key}")
EOF

# 步骤 4: 立即运行
python3 main.py
# 输出: API Key: sk-xxx...
# ✅ 环境变量加载成功

# 步骤 5: 添加业务逻辑
# ... 继续迭代
```

## 禁止的做法

### ❌ 一次性写完所有代码再测试
```python
# 写了 500 行代码
# 然后运行
# 结果：10 个错误，不知道从哪里开始修
```

### ❌ 假设代码能工作
```python
# "这个应该没问题，不用测试"
# 结果：上线后发现基础功能都不能用
```

### ❌ 忽略警告
```python
# 运行时有警告，但功能好像能用
# 结果：后续出现难以调试的问题
```

### ❌ 不验证依赖
```python
# 假设用户已经安装了所有依赖
# 结果：ImportError
```

## 强制执行

作为 AI 助手，我必须：

1. **写完任何可执行代码后，立即运行验证**
2. **发现错误后，立即修复并重新运行**
3. **不在未验证的代码基础上继续开发**
4. **每个功能点都要有明确的"可用"确认**

## 总结

**写代码 → 立即运行 → 发现问题 → 修复 → 再运行 → 确认可用 → 下一个功能**

这不是建议，这是强制要求。
