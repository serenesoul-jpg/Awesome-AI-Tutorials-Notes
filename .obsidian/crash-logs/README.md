# Obsidian 崩溃监控系统

## 📋 说明

这个监控系统会自动检测 Obsidian 的崩溃，并记录详细信息。

## 🚀 使用方法

### 方法1：双击启动（推荐）
直接双击 `.obsidian/启动崩溃监控.command` 文件，会打开终端窗口开始监控。

### 方法2：终端启动
```bash
cd ~/Desktop/All\ in\ one
./.obsidian/crash-monitor.sh
```

### 方法3：后台运行
```bash
cd ~/Desktop/All\ in\ one
nohup ./.obsidian/crash-monitor.sh > /dev/null 2>&1 &
```

## 📊 日志位置

崩溃日志保存在：
```
.obsidian/crash-logs/crash-log-YYYYMMDD.log
```

每天一个日志文件，例如：
- `crash-log-20260526.log` - 2026年5月26日的日志

## 📝 记录内容

每次检测到崩溃时，会自动记录：

1. **崩溃时间** - 精确到秒
2. **系统信息** - macOS 版本、内存使用情况
3. **崩溃报告** - 来自 `~/Library/Logs/DiagnosticReports/`
4. **应用日志** - Obsidian 的最后20行日志
5. **插件列表** - 当前启用的所有插件

## 🔍 查看日志

```bash
# 查看今天的日志
cat .obsidian/crash-logs/crash-log-$(date +%Y%m%d).log

# 实时监控日志
tail -f .obsidian/crash-logs/crash-log-$(date +%Y%m%d).log

# 查看所有崩溃记录
grep "检测到 Obsidian 崩溃" .obsidian/crash-logs/*.log
```

## ⚠️ 注意事项

1. **监控脚本需要保持运行** - 关闭终端窗口会停止监控
2. **后台运行** - 如果想让监控一直运行，使用方法3
3. **停止监控** - 在终端按 `Ctrl+C` 或关闭终端窗口

## 🛠️ 停止后台监控

如果使用后台运行，停止方法：
```bash
# 查找进程
ps aux | grep crash-monitor | grep -v grep

# 停止进程（替换 PID 为实际进程号）
kill <PID>
```

## 📈 分析崩溃模式

监控运行一段时间后，可以分析：
```bash
# 统计崩溃次数
grep -c "检测到 Obsidian 崩溃" .obsidian/crash-logs/*.log

# 查看崩溃时间分布
grep "检测到 Obsidian 崩溃" .obsidian/crash-logs/*.log | cut -d']' -f1
```

---

**创建时间**: 2026-05-26
**版本**: 1.0
