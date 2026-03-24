#!/usr/bin/env python3
"""
监控测试进度
"""
import time
import json
import os
from datetime import datetime

def monitor_sessions():
    """监控最新的会话文件"""
    print("正在监控会话文件...")
    print("按 Ctrl+C 停止\n")

    last_mtime = 0
    last_session = None

    try:
        while True:
            # 查找最新的会话文件
            sessions_dir = "data/sessions"
            if not os.path.exists(sessions_dir):
                print("等待会话目录创建...")
                time.sleep(2)
                continue

            session_files = []
            for f in os.listdir(sessions_dir):
                if f.startswith("session_") and f.endswith(".json"):
                    path = os.path.join(sessions_dir, f)
                    mtime = os.path.getmtime(path)
                    session_files.append((mtime, path, f))

            if not session_files:
                print("等待会话文件创建...")
                time.sleep(2)
                continue

            # 获取最新的会话文件
            session_files.sort(reverse=True)
            latest_mtime, latest_path, latest_name = session_files[0]

            # 检查是否有新内容
            if latest_mtime > last_mtime or latest_path != last_session:
                last_mtime = latest_mtime
                last_session = latest_path

                # 读取并显示会话内容
                try:
                    with open(latest_path, 'r', encoding='utf-8') as f:
                        session = json.load(f)

                    print(f"\n{'='*70}")
                    print(f"会话: {latest_name}")
                    print(f"时间: {datetime.fromtimestamp(latest_mtime).strftime('%Y-%m-%d %H:%M:%S')}")
                    print(f"{'='*70}")

                    # 显示任务信息
                    task = session.get("task", {})
                    print(f"任务: {task.get('description', 'N/A')}")
                    print(f"状态: {task.get('status', 'N/A')}")

                    # 显示迭代信息
                    iterations = session.get("iterations", [])
                    if iterations:
                        latest_iter = iterations[-1]
                        print(f"迭代次数: {len(iterations)}")
                        print(f"最新操作: {latest_iter.get('action', {}).get('action', 'N/A')}")
                        print(f"最新状态: {latest_iter.get('page_state', {}).get('url', 'N/A')[:100]}")

                        # 显示提取的数据
                        extracted = latest_iter.get('extracted_data')
                        if extracted:
                            data_type = extracted.get('data_type')
                            count = extracted.get('count', 0)
                            print(f"提取数据: {data_type}, 数量: {count}")

                except Exception as e:
                    print(f"读取会话文件失败: {e}")

            time.sleep(3)

    except KeyboardInterrupt:
        print("\n\n监控已停止")

if __name__ == "__main__":
    monitor_sessions()
