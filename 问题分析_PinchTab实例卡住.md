# PinchTab 实例卡住问题分析与解决方案

## 问题现象

```
HTTP 502/503 错误
实例状态显示 "running"，但无法获取标签页
```

## 根本原因

**多个 bridge 进程卡住，导致整个 PinchTab 服务异常**

```bash
# 查看进程
ps aux | grep pinchtab | grep bridge

# 发现多个 bridge 进程处于僵尸状态
jatsmith  67751  pinchtab-darwin-amd64 bridge
jatsmith  63518  pinchtab-darwin-amd64 bridge
jatsmith  63268  pinchtab-darwin-amd64 bridge
```

## 为什么会卡住？

1. **浏览器进程崩溃**：Chrome/Chromium 进程异常退出
2. **Bridge 进程未清理**：PinchTab 的 bridge 进程没有检测到浏览器崩溃
3. **状态不同步**：服务端认为实例还在运行，但实际已无法响应

## 解决方案

### 1. 立即修复（已实现）

创建了 `diagnose.py` 诊断工具：

```bash
python3 diagnose.py
```

功能：
- 检查所有实例的健康状态
- 识别不健康的实例（无法获取标签页）
- 杀死所有卡住的 bridge 进程
- 清理僵尸实例

### 2. 预防措施（已实现）

修改了 `live_browse.py`，添加智能实例管理：

```python
# 1. 检查实例状态
if instance_status in ["stopped", "stopping", "error"]:
    # 创建新实例
    
# 2. 验证实例健康
response = session.get(f"{base_url}/instances/{instance_id}/tabs")
if response.status_code != 200:
    print("实例不健康，请运行 diagnose.py")
    return
```

### 3. 最佳实践

#### 使用前检查
```python
# 每次使用前，先验证实例健康
response = session.get(f"{base_url}/instances/{instance_id}/tabs")
if response.status_code != 200:
    # 实例不健康，需要清理
    pass
```

#### 操作失败时清理
```python
try:
    # PinchTab 操作
    pass
except Exception as e:
    # 失败时，不要继续使用这个实例
    # 运行 diagnose.py 清理
    pass
```

#### 避免重复创建
```python
# 检查实例是否已存在
instances = session.get(f"{base_url}/instances").json()
for inst in instances:
    if inst["profileName"] == "my_profile":
        if inst["status"] == "running":
            # 使用现有实例
            pass
        else:
            # 状态异常，创建新的
            pass
```

## 未来改进方向

### 1. 自动健康检查
```python
def ensure_healthy_instance(session, base_url, profile_name):
    """确保实例健康，自动修复"""
    # 1. 查找实例
    # 2. 检查健康状态
    # 3. 不健康则自动清理并重建
    pass
```

### 2. 超时保护
```python
# 所有 PinchTab 操作都加超时
response = session.get(url, timeout=10)
```

### 3. 定期清理
```python
# 程序退出时清理
import atexit

def cleanup():
    """清理所有实例"""
    pass

atexit.register(cleanup)
```

### 4. 监控和告警
```python
# 记录实例状态
# 异常时发送告警
```

## 总结

**问题**：Bridge 进程卡住 → 实例无法响应 → HTTP 502/503

**解决**：
1. 诊断工具：`diagnose.py` 清理僵尸进程
2. 智能管理：检查实例状态，自动创建新实例
3. 最佳实践：使用前检查、失败时清理、避免重复创建

**预防**：
- 每次使用前验证健康状态
- 操作失败立即清理
- 程序退出时清理资源
- 添加超时保护
