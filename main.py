#!/usr/bin/env python3
"""
抖音视频自动发布工具 - 第一版本
功能：登录抖音 + 上传视频 + AI 生成标题 + 立即发布
"""

import os
import time
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量（覆盖 shell 中的旧值）
load_dotenv(override=True)

def check_environment():
    """检查运行环境"""
    print("="*70)
    print("抖音视频自动发布工具 - 环境检查")
    print("="*70)
    
    # 1. 检查 DeepSeek API Key
    print("\n1️⃣  检查 DeepSeek API Key...")
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        print("   ❌ 未设置 DEEPSEEK_API_KEY")
        return False
    print(f"   ✅ API Key: {api_key[:15]}...")
    
    # 2. 检查 PinchTab
    print("\n2️⃣  检查 PinchTab...")
    import subprocess
    try:
        result = subprocess.run(["pinchtab", "--help"], 
                              capture_output=True, 
                              timeout=2)
        if result.returncode == 0:
            print("   ✅ PinchTab 已安装")
        else:
            print("   ❌ PinchTab 未安装")
            return False
    except Exception as e:
        print(f"   ❌ PinchTab 检查失败: {e}")
        return False
    
    # 3. 检查 videos 文件夹
    print("\n3️⃣  检查 videos 文件夹...")
    videos_dir = Path("./videos")
    if not videos_dir.exists():
        print("   ⚠️  videos 文件夹不存在，正在创建...")
        videos_dir.mkdir(parents=True)
        print("   ✅ videos 文件夹已创建")
    else:
        print("   ✅ videos 文件夹存在")
    
    # 检查是否有视频文件
    video_files = list(videos_dir.glob("*.mp4"))
    if not video_files:
        print("   ⚠️  videos 文件夹中没有 .mp4 文件")
        print("   💡 请将视频文件放入 ./videos/ 文件夹")
    else:
        print(f"   ✅ 找到 {len(video_files)} 个视频文件")
        for vf in video_files[:3]:  # 只显示前3个
            print(f"      - {vf.name}")
    
    print("\n" + "="*70)
    print("✅ 环境检查完成")
    print("="*70)
    return True

def main():
    """主函数"""
    # 1. 检查环境
    if not check_environment():
        print("\n❌ 环境检查失败，请修复后重试")
        return
    
    print("\n✅ 环境正常，开始执行...")
    
    # 2. 登录抖音
    from douyin_client import DouyinClient
    
    # 加载 DeepSeek API Key
    deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")
    
    client = DouyinClient(deepseek_api_key)
    try:
        client.start()
        
        if not client.login():
            print("\n❌ 登录失败或超时")
            return
        
        print("\n🎉 登录成功！")
        
        # 3. 切换到 PinchTab
        client.switch_to_pinchtab()
        
        # 4. 验证登录状态
        if not client.verify_login():
            print("\n❌ PinchTab 登录验证失败")
            return
        
        print("\n✅ 系统已就绪，可以开始上传视频")
        
        # 5. 查找视频文件
        videos_dir = Path("./videos")
        video_files = list(videos_dir.glob("*.mp4"))
        
        if not video_files:
            print("\n⚠️  没有找到视频文件，等待中...")
            print("按 Ctrl+C 退出...")
            while True:
                time.sleep(1)
        else:
            # 上传第一个视频
            video_path = video_files[0]
            print(f"\n📹 准备上传: {video_path.name}")
            client.upload_video(video_path)
            
            print("\n✅ 上传完成！")
            
    except KeyboardInterrupt:
        print("\n\n👋 用户退出")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
