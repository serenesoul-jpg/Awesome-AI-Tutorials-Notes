#!/bin/bash

# Obsidian 崩溃监控脚本
# 用途：监控 Obsidian 进程，记录崩溃时的详细信息

LOG_DIR="$HOME/Desktop/All in one/.obsidian/crash-logs"
LOG_FILE="$LOG_DIR/crash-log-$(date +%Y%m%d).log"
OBSIDIAN_PROCESS="Obsidian"

# 创建日志目录
mkdir -p "$LOG_DIR"

# 记录日志函数
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# 获取 Obsidian 进程信息
get_obsidian_info() {
    ps aux | grep -i "$OBSIDIAN_PROCESS" | grep -v grep | grep -v "crash-monitor"
}

# 记录崩溃信息
log_crash() {
    log_message "=========================================="
    log_message "⚠️  检测到 Obsidian 崩溃！"
    log_message "=========================================="

    # 记录系统信息
    log_message "系统信息："
    log_message "  - macOS 版本: $(sw_vers -productVersion)"
    log_message "  - 内存使用: $(vm_stat | grep 'Pages free' | awk '{print $3}')"

    # 检查最近的崩溃报告
    log_message ""
    log_message "最近的崩溃报告："
    latest_crash=$(ls -t ~/Library/Logs/DiagnosticReports/Obsidian*.crash 2>/dev/null | head -1)
    if [ -n "$latest_crash" ]; then
        log_message "  - 文件: $latest_crash"
        log_message "  - 时间: $(stat -f '%Sm' -t '%Y-%m-%d %H:%M:%S' "$latest_crash")"
        log_message ""
        log_message "崩溃报告摘要："
        head -50 "$latest_crash" >> "$LOG_FILE"
    else
        log_message "  - 未找到崩溃报告文件"
    fi

    # 检查 Obsidian 日志
    log_message ""
    log_message "Obsidian 应用日志（最后20行）："
    tail -20 "$HOME/Library/Application Support/obsidian/obsidian.log" >> "$LOG_FILE"

    # 记录活跃插件
    log_message ""
    log_message "已启用的插件："
    if [ -f "$HOME/Desktop/All in one/.obsidian/community-plugins.json" ]; then
        cat "$HOME/Desktop/All in one/.obsidian/community-plugins.json" >> "$LOG_FILE"
    fi

    log_message ""
    log_message "=========================================="
    log_message ""
}

# 主监控循环
log_message "🚀 开始监控 Obsidian 进程..."
log_message "日志文件: $LOG_FILE"
log_message ""

was_running=false
last_pid=""

while true; do
    current_info=$(get_obsidian_info)

    if [ -n "$current_info" ]; then
        # Obsidian 正在运行
        current_pid=$(echo "$current_info" | awk '{print $2}' | head -1)
        memory=$(echo "$current_info" | awk '{print $6}' | head -1)

        if [ "$was_running" = false ]; then
            # 首次启动
            log_message "✅ Obsidian 已启动 (PID: $current_pid, 内存: $memory KB)"
            was_running=true
            last_pid="$current_pid"
        elif [ "$current_pid" != "$last_pid" ]; then
            # PID 变化 = 崩溃后重启
            log_message "⚠️  检测到 PID 变化: $last_pid → $current_pid"
            log_crash
            log_message "✅ Obsidian 已重启 (新 PID: $current_pid, 内存: $memory KB)"
            last_pid="$current_pid"
        fi
    else
        # Obsidian 未运行
        if [ "$was_running" = true ]; then
            # 刚刚崩溃且未重启
            log_crash
            was_running=false
            last_pid=""
        fi
    fi

    # 每2秒检查一次（更快捕获崩溃）
    sleep 2
done
