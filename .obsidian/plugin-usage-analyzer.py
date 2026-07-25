#!/usr/bin/env python3
"""
Obsidian 插件使用频率分析器
通过扫描笔记内容中的插件特征（语法、标记、文件类型等）来推断插件实际使用频率
"""

import os
import re
import json
from collections import Counter, defaultdict
from pathlib import Path

VAULT_PATH = "/Users/rocalight/Desktop/All in one"
OBSIDIAN_PATH = os.path.join(VAULT_PATH, ".obsidian")

# 插件特征映射：插件ID -> 检测规则
PLUGIN_SIGNATURES = {
    # 数据查询
    "dataview": {
        "patterns": [r"```dataview", r"\bdataview\b", r"TABLE\s+\w+\s+FROM", r"LIST\s+FROM", r"CALENDAR\s+FROM"],
        "file_types": [],
        "description": "数据查询与表格"
    },
    # 思维导图
    "obsidian-markmind": {
        "patterns": [r"```mindmap", r"#mindmap", r"markmind"],
        "file_types": [".mindmap", ".mm"],
        "description": "思维导图"
    },
    "obsidian-mindmap-nextgen": {
        "patterns": [r"```mindmap", r"mindmap-nextgen"],
        "file_types": [],
        "description": "思维导图(nextgen)"
    },
    # Excalidraw
    "obsidian-excalidraw-plugin": {
        "patterns": [r"\[\[.*\.excalidraw", r"\.excalidraw"],
        "file_types": [".excalidraw.md", ".excalidraw"],
        "description": "手绘图表"
    },
    # 日历/日记
    "calendar": {
        "patterns": [r"\d{4}-\d{2}-\d{2}\.md", r"daily note", r"日记"],
        "file_types": [],
        "description": "日历与日记",
        "special_check": "daily_notes"
    },
    # Templater
    "templater-obsidian": {
        "patterns": [r"<%", r"%>", r"tp\.", r"templater"],
        "file_types": [],
        "description": "模板引擎"
    },
    # QuickAdd
    "quickadd": {
        "patterns": [r"quickadd", r"{{VALUE"],
        "file_types": [],
        "description": "快速添加"
    },
    # 表格编辑
    "table-editor-obsidian": {
        "patterns": [r"advanced.?tables", r"table-editor"],
        "file_types": [],
        "description": "高级表格编辑"
    },
    # Mermaid
    "mermaid-tools": {
        "patterns": [r"```mermaid", r"mermaid"],
        "file_types": [],
        "description": "Mermaid 图表工具"
    },
    # PDF++
    "pdf-plus": {
        "patterns": [r"\[\[.*\.pdf", r"\.pdf\|", r"pdf\+\+"],
        "file_types": [".pdf"],
        "description": "PDF 批注与阅读"
    },
    # 批注
    "obsidian-annotator": {
        "patterns": [r"annotation-target::", r"annotator"],
        "file_types": [],
        "description": "PDF/EPUB 批注"
    },
    # LaTeX
    "obsidian-latex-suite": {
        "patterns": [r"\\\w+\{", r"\\begin\{", r"\\frac\{", r"\\sum_", r"\\int_", r"\\[\s*\S", r"\$\$"],
        "file_types": [],
        "description": "LaTeX 公式套件"
    },
    # Linter
    "obsidian-linter": {
        "patterns": [],
        "file_types": [],
        "description": "格式规范化",
        "note": "被动使用，无法从内容检测"
    },
    # 图片缩放
    "mousewheel-image-zoom": {
        "patterns": [r"!\[\[.*\.(png|jpg|jpeg|gif|webp)\|", r"!\[.*\]\(.*\)\|"],
        "file_types": [],
        "description": "鼠标滚轮图片缩放"
    },
    # 图片重命名
    "obsidian-paste-image-rename": {
        "patterns": [],
        "file_types": [],
        "description": "粘贴图片自动重命名",
        "note": "被动使用，无法从内容检测"
    },
    # 骰子
    "obsidian-dice-roller": {
        "patterns": [r"`dice:", r"`dice-roll:", r"\b\d*d\d+\b"],
        "file_types": [],
        "description": "骰子投掷"
    },
    # 主页
    "homepage": {
        "patterns": [r"homepage", r"00_HOME"],
        "file_types": [],
        "description": "主页导航"
    },
    # 搜索
    "omnisearch": {
        "patterns": [],
        "file_types": [],
        "description": "全文搜索",
        "note": "被动使用，无法从内容检测"
    },
    # 样式设置
    "obsidian-style-settings": {
        "patterns": [r"cssclass:", r"style-settings"],
        "file_types": [],
        "description": "主题样式设置",
        "note": "配置型插件"
    },
    "obsidian-minimal-settings": {
        "patterns": [],
        "file_types": [],
        "description": "Minimal 主题设置",
        "note": "配置型插件"
    },
    # 编辑工具栏
    "editing-toolbar": {
        "patterns": [],
        "file_types": [],
        "description": "编辑工具栏",
        "note": "UI型插件，无法从内容检测"
    },
    # 导出
    "obsidian-enhancing-export": {
        "patterns": [r"\.tex", r"\.pdf", r"\.docx"],
        "file_types": [".tex"],
        "description": "增强导出"
    },
    # 正则管道
    "obsidian-regex-pipeline": {
        "patterns": [r"regex-pipeline", r"regex"],
        "file_types": [],
        "description": "正则批量处理"
    },
    # 文件批量处理
    "obsidian-file-cooker": {
        "patterns": [],
        "file_types": [],
        "description": "文件批量处理",
        "note": "无法从内容检测"
    },
    # 大纲
    "obsidian-outliner": {
        "patterns": [],
        "file_types": [],
        "description": "大纲编辑",
        "note": "UI型插件，无法从内容检测"
    },
    # 字典
    "obsidian-dictionary-plugin": {
        "patterns": [],
        "file_types": [],
        "description": "词典查询",
        "note": "无法从内容检测"
    },
    # 图片增强
    "oz-image-plugin": {
        "patterns": [r"oz-image", r"image-gallery"],
        "file_types": [],
        "description": "图片增强显示"
    },
    # Open Gate
    "open-gate": {
        "patterns": [r"open-gate", r"gate://"],
        "file_types": [],
        "description": "网页嵌入"
    },
    # Claudian
    "claudian": {
        "patterns": [r"claudian", r"claude"],
        "file_types": [],
        "description": "Claude AI 助手"
    },
    "realclaudian": {
        "patterns": [r"realclaudian", r"claude"],
        "file_types": [],
        "description": "Claude AI 助手(Real)"
    },
    # 动态嵌入
    "obsidian-dynbedded": {
        "patterns": [r"dynbedded", r"!\[\[.*#.*\]\]"],
        "file_types": [],
        "description": "动态嵌入"
    },
    # 幻灯片
    "obsidian-advanced-slides": {
        "patterns": [r"```slides", r"advanced-slides", r"slide:"],
        "file_types": [],
        "description": "幻灯片演示"
    },
}


def scan_vault(vault_path):
    """扫描 vault 中的所有笔记文件"""
    notes = []
    file_types = Counter()

    for root, dirs, files in os.walk(vault_path):
        # 跳过 .obsidian 目录
        if '.obsidian' in root:
            continue

        for file in files:
            file_path = os.path.join(root, file)
            rel_path = os.path.relpath(file_path, vault_path)

            # 记录文件类型
            ext = os.path.splitext(file)[1].lower()
            file_types[ext] += 1

            # 只读取文本文件
            if ext in ['.md', '.txt', '.canvas']:
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    notes.append({
                        'path': rel_path,
                        'content': content,
                        'ext': ext
                    })
                except Exception as e:
                    pass

    return notes, file_types


def analyze_plugin_usage(notes, file_types):
    """分析插件使用情况"""
    results = {}

    for plugin_id, signature in PLUGIN_SIGNATURES.items():
        match_count = 0
        matched_files = set()

        # 通过内容模式匹配
        for pattern in signature.get("patterns", []):
            try:
                regex = re.compile(pattern, re.IGNORECASE)
                for note in notes:
                    matches = regex.findall(note['content'])
                    if matches:
                        match_count += len(matches)
                        matched_files.add(note['path'])
            except re.error:
                continue

        # 通过文件类型匹配
        for ft in signature.get("file_types", []):
            for ext, count in file_types.items():
                if ft in ext or ext in ft:
                    match_count += count

        # 特殊检查
        if signature.get("special_check") == "daily_notes":
            # 检查是否有日记文件
            daily_pattern = re.compile(r"\d{4}-\d{2}-\d{2}\.md")
            for note in notes:
                if daily_pattern.search(note['path']):
                    match_count += 1
                    matched_files.add(note['path'])

        results[plugin_id] = {
            "matches": match_count,
            "files": len(matched_files),
            "description": signature["description"],
            "note": signature.get("note", ""),
            "sample_files": list(matched_files)[:5]
        }

    return results


def get_installed_plugins():
    """获取已安装的插件列表"""
    plugins_path = os.path.join(OBSIDIAN_PATH, "plugins")
    if not os.path.exists(plugins_path):
        return []

    installed = []
    for item in os.listdir(plugins_path):
        item_path = os.path.join(plugins_path, item)
        if os.path.isdir(item_path) and not item.startswith('.'):
            installed.append(item)

    return installed


def get_enabled_plugins():
    """获取已启用的插件列表"""
    config_path = os.path.join(OBSIDIAN_PATH, "community-plugins.json")
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except:
            return []
    return []


def print_report(results, installed, enabled, file_types, total_notes):
    """打印分析报告"""
    print("=" * 70)
    print("📊 Obsidian 插件使用频率分析报告")
    print("=" * 70)
    print(f"\n📁 Vault 统计:")
    print(f"   笔记总数: {total_notes}")
    print(f"   已安装插件: {len(installed)}")
    print(f"   已启用插件: {len(enabled)}")
    print(f"\n📄 文件类型分布:")
    for ext, count in file_types.most_common(10):
        print(f"   {ext or '(无扩展名)'}: {count} 个")

    print("\n" + "=" * 70)
    print("🔥 插件使用频率排名")
    print("=" * 70)

    # 按匹配次数排序
    sorted_results = sorted(
        results.items(),
        key=lambda x: x[1]["matches"],
        reverse=True
    )

    # 分类显示
    high_usage = []
    medium_usage = []
    low_usage = []
    no_usage = []
    unknown = []

    for plugin_id, data in sorted_results:
        if plugin_id not in installed and plugin_id not in enabled:
            unknown.append((plugin_id, data))
            continue

        if data["note"]:
            # 被动使用型插件
            high_usage.append((plugin_id, data))
        elif data["matches"] > 50:
            high_usage.append((plugin_id, data))
        elif data["matches"] > 5:
            medium_usage.append((plugin_id, data))
        elif data["matches"] > 0:
            low_usage.append((plugin_id, data))
        else:
            no_usage.append((plugin_id, data))

    print("\n🟢 高频使用（>50次匹配 或 被动必备）:")
    print("-" * 70)
    for pid, data in high_usage:
        status = "✅" if pid in enabled else "⚠️"
        note = f" [{data['note']}]" if data['note'] else ""
        print(f"   {status} {pid:35s} | 匹配: {data['matches']:4d} | 文件: {data['files']:3d} | {data['description']}{note}")

    print("\n🟡 中频使用（5-50次匹配）:")
    print("-" * 70)
    for pid, data in medium_usage:
        status = "✅" if pid in enabled else "⚠️"
        print(f"   {status} {pid:35s} | 匹配: {data['matches']:4d} | 文件: {data['files']:3d} | {data['description']}")
        if data['sample_files']:
            print(f"      └─ 示例: {', '.join(data['sample_files'][:2])}")

    print("\n🟠 低频使用（1-5次匹配）:")
    print("-" * 70)
    for pid, data in low_usage:
        status = "✅" if pid in enabled else "⚠️"
        print(f"   {status} {pid:35s} | 匹配: {data['matches']:4d} | 文件: {data['files']:3d} | {data['description']}")
        if data['sample_files']:
            print(f"      └─ 示例: {', '.join(data['sample_files'][:2])}")

    print("\n🔴 无使用痕迹（0次匹配）:")
    print("-" * 70)
    for pid, data in no_usage:
        status = "✅" if pid in enabled else "⚠️"
        print(f"   {status} {pid:35s} | 匹配: {data['matches']:4d} | 文件: {data['files']:3d} | {data['description']}")

    print("\n⚪ 未安装/未启用的插件（但有使用痕迹）:")
    print("-" * 70)
    for pid, data in unknown:
        if data["matches"] > 0:
            print(f"   📌 {pid:35s} | 匹配: {data['matches']:4d} | 文件: {data['files']:3d} | {data['description']}")

    # 建议删除列表
    print("\n" + "=" * 70)
    print("🗑️  建议删除的插件（已启用但无使用痕迹）")
    print("=" * 70)
    for pid, data in no_usage:
        if pid in enabled and not data["note"]:
            print(f"   ❌ {pid} — {data['description']}")

    print("\n" + "=" * 70)
    print("💡 说明:")
    print("   ✅ = 已启用   ⚠️ = 已安装但未启用   📌 = 有痕迹但未安装")
    print("   被动使用型插件（如 linter、omnisearch）无法从内容检测")
    print("=" * 70)


def main():
    print("🔍 正在扫描 Vault...")
    notes, file_types = scan_vault(VAULT_PATH)
    print(f"   找到 {len(notes)} 个文本文件")

    print("🔍 正在分析插件使用痕迹...")
    results = analyze_plugin_usage(notes, file_types)

    print("🔍 正在读取插件配置...")
    installed = get_installed_plugins()
    enabled = get_enabled_plugins()

    print_report(results, installed, enabled, file_types, len(notes))


if __name__ == "__main__":
    main()
