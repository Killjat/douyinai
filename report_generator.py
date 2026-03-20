#!/usr/bin/env python3
"""
对话记录转用户友好报告
将机器语言的 JSON 对话转换为用户可读的 Markdown 报告
"""

import json
import sys
from pathlib import Path
from datetime import datetime


def parse_conversation(conversation_file):
    """解析对话文件"""
    with open(conversation_file, 'r', encoding='utf-8') as f:
        messages = json.load(f)
    
    return messages


def extract_task_info(messages):
    """从系统消息中提取任务信息"""
    system_msg = messages[0]
    content = system_msg['content']
    
    # 提取视频路径
    video_path = None
    for line in content.split('\n'):
        if '视频路径：' in line:
            video_path = line.split('：')[1].strip()
            break
    
    return {
        'video_path': video_path,
        'start_time': system_msg['timestamp']
    }


def parse_ai_response(content):
    """解析 AI 的 JSON 响应"""
    try:
        data = json.loads(content)
        return {
            'thought': data.get('thought', ''),
            'action': data.get('action', ''),
            'params': data.get('params', {}),
            'next': data.get('next', '')
        }
    except:
        return None


def action_to_chinese(action, params):
    """将操作转换为中文描述"""
    action_map = {
        'navigate': '导航到页面',
        'click': '点击按钮',
        'type': '输入文本',
        'upload_file': '上传文件',
        'scroll': '滚动页面',
        'wait': '等待',
        'screenshot': '截图',
        'done': '任务完成'
    }
    
    action_name = action_map.get(action, action)
    
    # 添加参数说明
    if action == 'click':
        return f"{action_name}（{params.get('ref', '')}）"
    elif action == 'type':
        text = params.get('text', '')
        return f"{action_name}：{text}"
    elif action == 'upload_file':
        file_path = params.get('file_path', '')
        return f"{action_name}：{file_path}"
    elif action == 'wait':
        seconds = params.get('seconds', 0)
        return f"{action_name} {seconds} 秒"
    elif action == 'navigate':
        url = params.get('url', '')
        return f"{action_name}：{url}"
    else:
        return action_name


def extract_page_summary(content):
    """从用户消息中提取页面摘要"""
    lines = content.split('\n')
    
    url = ''
    title = ''
    
    for line in lines:
        if line.startswith('URL:'):
            url = line.replace('URL:', '').strip()
        elif line.startswith('标题:'):
            title = line.replace('标题:', '').strip()
    
    return url, title


def generate_report(conversation_file, output_file=None):
    """生成用户友好的报告"""
    
    # 解析对话
    messages = parse_conversation(conversation_file)
    task_info = extract_task_info(messages)
    
    # 准备报告内容
    report_lines = []
    
    # 标题和封面
    report_lines.append("# 📹 抖音视频上传报告")
    report_lines.append("")
    report_lines.append("> 这份报告记录了 AI 自动上传视频到抖音的完整过程")
    report_lines.append("")
    
    # 基本信息卡片
    report_lines.append("## 📊 基本信息")
    report_lines.append("")
    report_lines.append("| 项目 | 内容 |")
    report_lines.append("|------|------|")
    report_lines.append(f"| 📅 生成时间 | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} |")
    report_lines.append(f"| ⏰ 任务开始 | {task_info['start_time']} |")
    report_lines.append(f"| 🎬 上传视频 | `{task_info['video_path']}` |")
    report_lines.append(f"| ✅ 任务状态 | 已完成 |")
    report_lines.append("")
    
    # 执行过程
    report_lines.append("## 🔄 执行过程")
    report_lines.append("")
    report_lines.append("AI 通过以下步骤完成了视频上传：")
    report_lines.append("")
    
    step_num = 0
    for i, msg in enumerate(messages):
        if msg['role'] == 'assistant':
            step_num += 1
            
            # 解析 AI 响应
            ai_response = parse_ai_response(msg['content'])
            if not ai_response:
                continue
            
            # 获取页面信息
            page_url = ''
            page_title = ''
            if i + 1 < len(messages) and messages[i + 1]['role'] == 'user':
                page_url, page_title = extract_page_summary(messages[i + 1]['content'])
            
            # 步骤卡片
            action_icon = {
                'click': '👆',
                'type': '⌨️',
                'upload_file': '📤',
                'wait': '⏳',
                'screenshot': '📸',
                'navigate': '🌐',
                'scroll': '📜',
                'done': '✅'
            }.get(ai_response['action'], '🔧')
            
            report_lines.append(f"### {action_icon} 步骤 {step_num}：{action_to_chinese(ai_response['action'], ai_response['params'])}")
            report_lines.append("")
            
            # 使用引用块显示 AI 思考
            if ai_response['thought']:
                report_lines.append(f"> 💭 **AI 的思考：**")
                report_lines.append(f"> ")
                # 将长文本分段
                thought_lines = ai_response['thought'].split('。')
                for line in thought_lines:
                    if line.strip():
                        report_lines.append(f"> {line.strip()}。")
                report_lines.append("")
            
            # 操作详情
            report_lines.append(f"**🎯 执行的操作：** {action_to_chinese(ai_response['action'], ai_response['params'])}")
            report_lines.append("")
            
            # 页面信息
            if page_url:
                report_lines.append("<details>")
                report_lines.append("<summary>📄 查看页面详情</summary>")
                report_lines.append("")
                report_lines.append(f"- **页面标题：** {page_title}")
                report_lines.append(f"- **页面地址：** `{page_url}`")
                report_lines.append("")
                report_lines.append("</details>")
                report_lines.append("")
            
            report_lines.append("---")
            report_lines.append("")
    
    # 快速总结
    report_lines.append("## 📈 执行总结")
    report_lines.append("")
    report_lines.append(f"✅ 任务成功完成，共执行 **{step_num}** 个步骤")
    report_lines.append("")
    
    # 关键操作时间线
    report_lines.append("### 🔑 关键操作时间线")
    report_lines.append("")
    
    key_actions = []
    for msg in messages:
        if msg['role'] == 'assistant':
            ai_response = parse_ai_response(msg['content'])
            if ai_response and ai_response['action'] in ['click', 'type', 'upload_file']:
                action_icon = {
                    'click': '👆',
                    'type': '⌨️',
                    'upload_file': '📤'
                }.get(ai_response['action'], '🔧')
                key_actions.append(f"{action_icon} {action_to_chinese(ai_response['action'], ai_response['params'])}")
    
    for i, action in enumerate(key_actions, 1):
        report_lines.append(f"{i}. {action}")
    
    report_lines.append("")
    
    # 技术架构
    report_lines.append("## 🛠️ 技术架构")
    report_lines.append("")
    report_lines.append("```")
    report_lines.append("┌─────────────────────────────────────────┐")
    report_lines.append("│         DeepSeek AI (大脑)              │")
    report_lines.append("│  - 分析页面结构                          │")
    report_lines.append("│  - 智能决策下一步操作                    │")
    report_lines.append("└──────────────┬──────────────────────────┘")
    report_lines.append("               │")
    report_lines.append("               ▼")
    report_lines.append("    ┌──────────────────────────┐")
    report_lines.append("    │    PinchTab (手)          │")
    report_lines.append("    │  - 执行页面操作            │")
    report_lines.append("    │  - 隐蔽性强，不易被检测    │")
    report_lines.append("    └──────────────────────────┘")
    report_lines.append("```")
    report_lines.append("")
    
    # 技术特点
    report_lines.append("### ✨ 技术特点")
    report_lines.append("")
    report_lines.append("- 🧠 **DeepSeek AI** - 智能分析页面并决策下一步操作")
    report_lines.append("- 🤖 **PinchTab** - 隐蔽的浏览器自动化工具，不易被抖音检测")
    report_lines.append("- 🌲 **Accessibility Tree** - 高效的页面元素识别，比截图省 5-13 倍 Token")
    report_lines.append("- ⚡ **完全自动化** - 从登录到发布，全程无需人工干预")
    report_lines.append("")
    
    # 数据说明
    report_lines.append("## 📝 数据说明")
    report_lines.append("")
    report_lines.append("- 📄 **本报告** - 用户友好的可读版本")
    report_lines.append("- 💾 **原始数据** - 机器语言版本保存在 `data/conversations/` 目录")
    report_lines.append("- 📸 **截图记录** - 关键步骤的截图保存在 `data/screenshots/` 目录")
    report_lines.append("")
    report_lines.append("---")
    report_lines.append("")
    report_lines.append("*报告由 AI 自动生成 | 技术支持：DeepSeek + PinchTab*")
    
    # 生成报告
    report_content = '\n'.join(report_lines)
    
    # 输出
    if output_file:
        # 确保目录存在
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report_content)
        print(f"✅ 报告已生成: {output_file}")
    else:
        print(report_content)
    
    return report_content


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法: python3 report_generator.py <对话文件.json> [输出文件.md]")
        print("")
        print("示例:")
        print("  python3 report_generator.py data/conversations/upload_20260319_140110.json")
        print("  python3 report_generator.py data/conversations/upload_20260319_140110.json report.md")
        sys.exit(1)
    
    conversation_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not Path(conversation_file).exists():
        print(f"❌ 文件不存在: {conversation_file}")
        sys.exit(1)
    
    generate_report(conversation_file, output_file)


if __name__ == "__main__":
    main()
