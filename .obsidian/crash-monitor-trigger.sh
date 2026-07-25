#!/bin/bash

# Obsidian 崩溃监控脚本 - 触发式版本
# 使用 launchd 监控进程退出事件

LOG_DIR="$HOME/Desktop/All in one/.obsidian/crash-logs"
LOG_FILE="$LOG_DIR/crash-log-$(date +%Y%m%d).log"

# 创建日志目录
mkdir -p "$LOG_DIR"

# 记录日志函数
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# 记录崩溃信息
log_crash() {
    log_message "=========================================="
    log_message "⚠️  检测到 Obsidian 进程终止！"
    log_message "=========================================="

    # 记录系统信息
    log_message "系统信息："
    log_message "  - macOS 版本: $(sw_vers -productVersion)"
    log_message "  - 可用内存: $(vm_stat | grep 'Pages free' | awk '{print int($3 * 4096 / 1024 / 1024)} " MB"')"
    log_message "  - 系统负载: $(uptime | awk -F'load average:' '{print $2}')"

    # 检查最近的崩溃报告
    log_message ""
    log_message "最近的崩溃报告："
    latest_crash=$(ls -t ~/Library/Logs/DiagnosticReports/Obsidian*.crash ~/Library/Logs/DiagnosticReports/Obsidian*.ips 2>/dev/null | head -1)
    if [ -n "$latest_crash" ]; then
        crash_time=$(stat -f '%Sm' -t '%Y-%m-%d %H:%M:%S' "$latest_crash")
        log_message "  - 文件: $(basename "$latest_crash")"
        log_message "  - 时间: $crash_time"
        log_message ""
        log_message "崩溃报告摘要（前100行）："
        head -100 "$latest_crash" >> "$LOG_FILE"
    else
        log_message "  - 未找到系统崩溃报告（可能是正常退出）"
    fi

    # 检查 Obsidian 日志
    log_message ""
    log_message "Obsidian 应用日志（最后30行）："
    tail -30 "$HOME/Library/Application Support/obsidian/obsidian.log" >> "$LOG_FILE"

    # 记录活跃插件
    log_message ""
    log_message "已启用的插件："
    if [ -f "$HOME/Desktop/All in one/.obsidian/community-plugins.json" ]; then
        cat "$HOME/Desktop/All in one/.obsidian/community-plugins.json" >> "$LOG_FILE"
    fi

    # 检查是否有 Console 错误日志
    log_message ""
    log_message "系统日志（最近5分钟的 Obsidian 相关错误）："
    log show --predicate 'process == "Obsidian"' --last 5m --style syslog 2>/dev/null | grep -i -E "(error|fault|crash)" | tail -20 >> "$LOG_FILE"

    log_message ""
    log_message "=========================================="
    log_message ""
}

# 执行崩溃记录
log_crash
