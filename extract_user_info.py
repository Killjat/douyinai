#!/usr/bin/env python3
"""提取用户信息"""

import time
import re
from src.services.profile_service import ProfileService

service = ProfileService()

if service.client.connect(profile_name='cyberstroll跨境电商', headless=False):
    time.sleep(3)
    service.client.navigate('https://www.douyin.com/user/self')
    time.sleep(5)

    page_data = service.client.get_page_text()
    page_text = page_data.get('text', '')

    print('=== 智能解析用户信息 ===\n')

    # 查找模式：关键词 + 数字
    patterns = {
        '作品': r'作品\s*(\d+)',
        '粉丝': r'粉丝\s*(\d+)',
        '关注': r'关注\s*(\d+)',
        '获赞': r'获赞\s*(\d+)'
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, page_text)
        if match:
            value = match.group(1)
            print(f'{key}: {value}')
        else:
            print(f'{key}: 未找到')

    service.client.cleanup()
else:
    print('❌ 无法连接')
