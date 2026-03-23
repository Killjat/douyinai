#!/bin/bash
# 修复 PinchTab Profile 权限问题

echo "🔧 修复 PinchTab Profile 权限问题"
echo "=================================="

PROFILE_DIR="$HOME/.pinchtab/profiles"

echo ""
echo "1️⃣ 清除扩展属性..."
xattr -cr "$PROFILE_DIR" 2>/dev/null && echo "   ✅ 扩展属性已清除" || echo "   ⚠️  清除失败"

echo ""
echo "2️⃣ 修复目录权限..."
chmod -R u+rwX "$PROFILE_DIR" 2>/dev/null && echo "   ✅ 目录权限已修复" || echo "   ⚠️  修复失败"

echo ""
echo "3️⃣ 修复文件权限..."
find "$PROFILE_DIR" -type f -name "config.json" -exec chmod u+rw {} \; 2>/dev/null && echo "   ✅ 文件权限已修复" || echo "   ⚠️  修复失败"

echo ""
echo "4️⃣ 检查权限..."
for profile in "$PROFILE_DIR"/*; do
    if [ -d "$profile" ]; then
        profile_name=$(basename "$profile")
        config_file="$profile/.pinchtab-state/config.json"
        
        if [ -f "$config_file" ]; then
            perms=$(ls -l "$config_file" | awk '{print $1}')
            echo "   $profile_name: $perms"
        fi
    fi
done

echo ""
echo "=================================="
echo "✅ 修复完成"
echo ""
echo "💡 如果问题仍然存在，可能需要："
echo "   1. 重启 PinchTab 服务"
echo "   2. 给予 PinchTab 全磁盘访问权限（系统偏好设置 > 安全性与隐私 > 隐私 > 全磁盘访问）"
echo "   3. 检查是否有防病毒软件阻止访问"
