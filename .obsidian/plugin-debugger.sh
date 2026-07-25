#!/bin/bash

# Obsidian 插件排查工具
# 用途：逐步禁用插件，找出导致崩溃的插件

PLUGIN_DIR=".obsidian/plugins"
BACKUP_FILE=".obsidian/community-plugins.json.backup"
PLUGINS_FILE=".obsidian/community-plugins.json"

echo "🔍 Obsidian 插件排查工具"
echo "================================"
echo ""

# 备份当前插件配置
if [ ! -f "$BACKUP_FILE" ]; then
    cp "$PLUGINS_FILE" "$BACKUP_FILE"
    echo "✅ 已备份插件配置到: $BACKUP_FILE"
else
    echo "⚠️  发现已有备份: $BACKUP_FILE"
fi

echo ""
echo "📊 当前启用的插件："
cat "$PLUGINS_FILE" | jq -r '.[]' | nl

echo ""
echo "🎯 排查策略："
echo ""
echo "1️⃣  禁用可疑插件（AI 和思维导图插件）"
echo "   - claudian"
echo "   - realclaudian"
echo "   - obsidian-markmind"
echo "   - obsidian-mindmap-nextgen"
echo ""
echo "2️⃣  禁用资源密集型插件"
echo "   - dataview"
echo "   - templater-obsidian"
echo "   - omnisearch"
echo ""
echo "3️⃣  恢复所有插件"
echo ""

read -p "选择操作 (1/2/3/q退出): " choice

case $choice in
    1)
        echo "禁用可疑插件..."
        cat "$PLUGINS_FILE" | jq 'map(select(. != "claudian" and . != "realclaudian" and . != "obsidian-markmind" and . != "obsidian-mindmap-nextgen"))' > "$PLUGINS_FILE.tmp"
        mv "$PLUGINS_FILE.tmp" "$PLUGINS_FILE"
        echo "✅ 已禁用 4 个可疑插件"
        echo "请重启 Obsidian 测试"
        ;;
    2)
        echo "禁用资源密集型插件..."
        cat "$PLUGINS_FILE" | jq 'map(select(. != "dataview" and . != "templater-obsidian" and . != "omnisearch"))' > "$PLUGINS_FILE.tmp"
        mv "$PLUGINS_FILE.tmp" "$PLUGINS_FILE"
        echo "✅ 已禁用 3 个资源密集型插件"
        echo "请重启 Obsidian 测试"
        ;;
    3)
        echo "恢复所有插件..."
        cp "$BACKUP_FILE" "$PLUGINS_FILE"
        echo "✅ 已恢复所有插件"
        ;;
    q)
        echo "退出"
        exit 0
        ;;
    *)
        echo "❌ 无效选择"
        exit 1
        ;;
esac

echo ""
echo "📝 当前启用的插件数量: $(cat "$PLUGINS_FILE" | jq '. | length')"
