#!/bin/bash
# 账号管理功能使用示例

echo "=========================================="
echo "抖音账号管理功能 - 使用示例"
echo "=========================================="
echo ""

# 示例 1: 查看主页信息
echo "示例 1: 查看主页信息"
echo "命令: python3 cli.py account '查看我的主页信息'"
echo ""

# 示例 2: 编辑个人简介
echo "示例 2: 编辑个人简介"
echo "命令: python3 cli.py account '编辑个人简介为：AI自动化专家'"
echo ""

# 示例 3: 查看关注列表
echo "示例 3: 查看关注列表"
echo "命令: python3 cli.py account '查看我的关注列表'"
echo ""

# 示例 4: 查看粉丝数量
echo "示例 4: 查看粉丝数量"
echo "命令: python3 cli.py account '查看我的粉丝数量'"
echo ""

# 示例 5: 使用指定账号
echo "示例 5: 使用指定账号"
echo "命令: python3 cli.py account '查看主页' --account 张三"
echo ""

# 示例 6: 修改昵称
echo "示例 6: 修改昵称"
echo "命令: python3 cli.py account '修改昵称为：新昵称'"
echo ""

echo "=========================================="
echo "选择一个示例运行，或按 Ctrl+C 退出"
echo "=========================================="
echo ""

read -p "输入示例编号 (1-6): " choice

case $choice in
    1)
        echo "执行: 查看主页信息"
        python3 cli.py account "查看我的主页信息"
        ;;
    2)
        read -p "输入新的个人简介: " bio
        echo "执行: 编辑个人简介"
        python3 cli.py account "编辑个人简介为：$bio"
        ;;
    3)
        echo "执行: 查看关注列表"
        python3 cli.py account "查看我的关注列表"
        ;;
    4)
        echo "执行: 查看粉丝数量"
        python3 cli.py account "查看我的粉丝数量"
        ;;
    5)
        read -p "输入账号名称: " account
        echo "执行: 使用指定账号查看主页"
        python3 cli.py account "查看主页" --account "$account"
        ;;
    6)
        read -p "输入新昵称: " nickname
        echo "执行: 修改昵称"
        python3 cli.py account "修改昵称为：$nickname"
        ;;
    *)
        echo "无效的选择"
        exit 1
        ;;
esac
