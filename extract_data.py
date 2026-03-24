#!/usr/bin/env python3
"""提取用户数据"""
import json
import glob

sessions = glob.glob('data/sessions/session_*.json')
sessions.sort(reverse=True)

print('='*70)
print('已提取的用户数据')
print('='*70)

found = False
for session_file in sessions:
    try:
        with open(session_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        result = data.get('result', {})
        if result.get('success'):
            users = result.get('result', {}).get('users', [])
            if users:
                print(f'\n📁 会话: {data["session_id"]}')
                print(f'⏰ 时间: {data["timestamp"][:19]}')
                print(f'✅ 成功提取 {len(users)} 个用户\n')

                for i, user in enumerate(users, 1):
                    print(f'{i}. {user.get("昵称", "N/A")}')
                    print(f'   抖音号: {user.get("抖音号", "N/A")}')
                    print(f'   地区: {user.get("地区", "N/A")}')
                    print(f'   简介: {user.get("简介", "N/A")}')
                    print(f'   直播状态: {user.get("直播状态", "N/A")}')
                    print()
                print('-'*70)
                found = True
                break
    except:
        pass

if not found:
    print('\n❌ 未找到包含用户数据的成功会话')
