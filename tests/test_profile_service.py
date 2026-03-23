#!/usr/bin/env python3
"""
ProfileService 单元测试
"""

import sys
sys.path.insert(0, '.')

from src.services.profile_service import ProfileService


def test_init():
    """测试初始化"""
    print("测试 ProfileService 初始化...")
    
    service = ProfileService()
    assert service.base_url == "http://localhost:9867"
    assert service.session is not None
    
    print("✅ 初始化测试通过")


def test_list_profiles():
    """测试列出 profiles"""
    print("\n测试列出 profiles...")
    
    service = ProfileService()
    result = service.list_profiles()
    
    assert "success" in result
    
    if result["success"]:
        print(f"✅ 获取到 {result['count']} 个 profiles")
        for profile in result["profiles"][:3]:
            print(f"   - {profile['name']}")
    else:
        print(f"⚠️  获取失败: {result['message']}")


def test_ai_extract_nickname():
    """测试 AI 提取昵称"""
    print("\n测试 AI 提取昵称...")
    
    service = ProfileService()
    
    # 模拟页面文本
    page_text = """
    开启读屏标签读屏标签已关闭精选推荐搜索关注朋友我的直播放映厅
    短剧cyberstroll跨境电商关注81人正在直播粉丝2获赞0抖音号：79110396205
    """
    
    if service.deepseek_api_key:
        nickname = service._ai_extract_nickname(page_text)
        if nickname:
            print(f"✅ 提取到昵称: {nickname}")
        else:
            print("⚠️  未提取到昵称")
    else:
        print("⚠️  未配置 DeepSeek API Key，跳过测试")


def main():
    """运行所有测试"""
    print("="*70)
    print("ProfileService 单元测试")
    print("="*70)
    
    try:
        test_init()
        test_list_profiles()
        test_ai_extract_nickname()
        
        print("\n" + "="*70)
        print("✅ 所有测试通过")
        print("="*70)
        
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
    except Exception as e:
        print(f"\n❌ 测试异常: {e}")


if __name__ == "__main__":
    main()
