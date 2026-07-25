---
type: note
area: AI-Dev
tags: [claude-code, hooks, automation]
date: 2026-06-12
---

# Claude Code Hooks 完全指南

up: [[02_AREAS/AI开发/K3-工具平台与生态/Claude-Code/核心技巧/Claude Code的用法]]

---

## 什么是 Hooks

Hooks 是 [[Claude Code]] 中的事件驱动自动化脚本，在特定事件发生时自动执行。它们接收 JSON 输入并通过退出码和 JSON 输出与 Claude 通信。

与 [[Claude Code Slash Commands|Slash Commands]] 的区别：
- **Hooks**: 事件触发，自动执行
- **Commands**: 用户手动调用

---

## 已配置的 Hooks

| Hook | 事件 | 功能 |
|------|------|------|
| `auto-commit-on-stop-safe.py` | Stop | 安全自动提交 |
| `auto-format.py` | PostToolUse | 代码自动格式化 |
| `commit-grouping.py` | Stop | 提交分组 |
| `commit-reminder.py` | Stop | 提交提醒 |
| `graphify-update-on-push.py` | Stop | 知识图谱更新 |
| `security-check.py` | PostToolUse | 安全检查 |
| `session-start.py` | SessionStart | 会话启动通知 |
| `type-check-on-edit.py` | PostToolUse | 类型检查 |
| `validate-edit-write-params.py` | PreToolUse | 参数验证 |

---

## 事件类型（30种）

### 核心事件
| 事件 | 触发时机 | 可阻塞 |
|------|----------|--------|
| **SessionStart** | 会话开始 | 否 |
| **UserPromptSubmit** | 用户提交提示 | 是 |
| **PreToolUse** | 工具执行前 | 是 |
| **PostToolUse** | 工具执行后 | 否 |
| **Stop** | Claude 完成响应 | 是 |
| **SessionEnd** | 会话结束 | 否 |

### 完整事件列表
- **Tool Hooks**: PreToolUse, PostToolUse, PostToolUseFailure, PermissionRequest
- **Session Hooks**: SessionStart, SessionEnd, Stop, StopFailure, SubagentStart, SubagentStop
- **Task Hooks**: UserPromptSubmit, TaskCompleted, TaskCreated, TeammateIdle
- **Lifecycle Hooks**: ConfigChange, CwdChanged, FileChanged, PreCompact, PostCompact

---

## 工作原理

```
事件触发（如 Write 操作完成）
    ↓
匹配配置的 hooks（matcher 匹配 Tool 名称）
    ↓
执行 hook 脚本，传入 JSON 数据
    ↓
脚本处理并返回 JSON 结果
    ↓
Claude 根据结果决定继续/阻塞/添加上下文
```

---

## Hook 类型

| 类型 | 说明 | 示例 |
|------|------|------|
| `command` | 执行 shell 命令 | `python3 script.py` |
| `prompt` | LLM 评估 | 智能任务完成检查 |
| `http` | HTTP  webhook | 远程通知 |
| `mcp_tool` | MCP 工具调用 | 外部验证 |
| `agent` | 子代理评估 | 复杂检查 |

---

## 配置位置

```json
// ~/.claude/settings.json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Write|Edit",
      "hooks": [{
        "type": "command",
        "command": "python3 ~/.claude/hooks/security-check.py"
      }]
    }],
    "Stop": [{
      "hooks": [{
        "type": "command",
        "command": "python3 ~/.claude/hooks/auto-commit-on-stop-safe.py"
      }]
    }]
  }
}
```

---

## 与相关概念的关系

- [[Claude Code Skills]] - Skills 可以在 frontmatter 中定义组件级 hooks
- [[Claude Code Subagents]] - SubagentStop 事件可触发 hooks
- [[Claude Code MCP]] - MCP 工具可作为 hook 类型
- [[Claude Code Slash Commands]] - Commands 是手动触发，Hooks 是自动触发

---

## 最佳实践

1. **退出码规范**
   - `0`: 成功，继续执行
   - `2`: 阻塞错误，阻止操作
   - 其他: 非阻塞错误

2. **安全考虑**
   - 验证和清理所有输入
   - 引用 shell 变量: `"$VAR"`
   - 跳过敏感文件 (`.env`, `.git/`)
   - 使用 `$CLAUDE_PROJECT_DIR` 而非硬编码路径

3. **性能优化**
   - 设置合理的 timeout（默认 60 秒）
   - 避免阻塞主流程
   - 使用 `once: true` 限制执行次数

---

## 参考资源

- 官方文档: https://code.claude.com/docs/en/hooks
- 模板来源: [[claude-howto 仓库]]
- 配置示例: [[Claude Code 配置全景图]]

---

**Last Updated**: 2026-06-12
