---
type: note
area: AI-Dev
tags: [claude-code, slash-commands, 工具配置]
date: 2026-06-12
---

# Claude Code Slash Commands 完全指南

up: [[02_AREAS/AI开发/K3-工具平台与生态/Claude-Code/核心技巧/Claude Code的用法]]

---

## 什么是 Slash Commands

Slash Commands 是 [[Claude Code]] 中的用户调用快捷方式，以 Markdown 文件形式存储在 `.claude/commands/` 目录中。通过输入 `/命令名` 即可触发预设的工作流。

与 [[Skills]] 的区别：
- **Slash Commands**: 手动触发，适合特定任务
- **Skills**: 自动识别场景并调用，适合自动化工作流

---

## 已安装的 Commands

| 命令 | 文件 | 功能 | 使用场景 |
|------|------|------|----------|
| `/optimize` | `optimize.md` | 代码性能优化分析 | 审查代码瓶颈 |
| `/pr` | `pr.md` | PR 准备清单 | 提交代码前检查 |
| `/commit` | `commit.md` | 提交规范生成 | 生成 conventional commit |
| `/generate-api-docs` | `generate-api-docs.md` | API 文档生成 | 自动生成接口文档 |
| `/minutes` | `minutes.md` | 飞书妙记处理 | 提取会议行动项 |

---

## 工作原理

```
用户输入 /optimize
    ↓
Claude 读取 ~/.claude/commands/optimize.md
    ↓
解析 frontmatter 中的 description 和 allowed-tools
    ↓
按照文档中的指令执行分析
    ↓
返回结构化结果
```

---

## 文件格式规范

```markdown
---
description: 命令的功能描述
allowed-tools: Bash(git add:*), Bash(git status:*)  # 可选：限制可用工具
---

# 命令标题

具体的指令内容...
```

---

## 与相关概念的关系

- [[Claude Code Hooks]] - Hooks 是事件驱动的自动化，Commands 是手动触发
- [[Claude Code Skills]] - Skills 自动识别场景，Commands 需要显式调用
- [[Claude Code Subagents]] - Commands 可以触发 Subagents 执行复杂任务
- [[Claude Code MCP]] - Commands 可以调用 MCP 工具

---

## 最佳实践

1. **命名简洁** - 命令名应直观反映功能
2. **限制工具** - 使用 `allowed-tools` 减少权限请求
3. **模板化** - 将重复工作流抽象为命令
4. **版本控制** - 将 `.claude/commands/` 纳入 Git 管理

---

## 参考资源

- 官方文档: https://code.claude.com/docs/en/slash-commands
- 模板来源: [[claude-howto 仓库]]
- 相关概念: [[Claude Code 功能全景图]]

---

**Last Updated**: 2026-06-12
