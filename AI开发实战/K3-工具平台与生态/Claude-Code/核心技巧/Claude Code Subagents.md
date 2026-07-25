---
type: note
area: AI-Dev
tags: [claude-code, subagents, agent]
date: 2026-06-12
---

# Claude Code Subagents 完全指南

up: [[02_AREAS/AI开发/K3-工具平台与生态/Claude-Code/核心技巧/Claude Code的用法]]

---

## 什么是 Subagents

Subagents（子代理）是 [[Claude Code]] 中的专业化 AI 助手，具有隔离上下文和自定义提示词。主代理可以将任务委派给专门的 Subagent 处理。

与 [[Claude Code Slash Commands|Slash Commands]] 的区别：
- **Subagents**: 被主代理自动委派，有独立上下文
- **Commands**: 由用户显式调用，共享主上下文

---

## 已配置的 Subagents

| Agent | 文件 | 专长 | 触发场景 |
|-------|------|------|----------|
| `code-reviewer` | `code-reviewer.md` | 代码质量审查 | 代码修改后自动审查 |
| `test-engineer` | `test-engineer.md` | 测试策略 | 需要测试覆盖时 |
| `documentation-writer` | `documentation-writer.md` | 技术文档 | 生成文档时 |
| `secure-reviewer` | `secure-reviewer.md` | 安全审查 | 只读模式安全分析 |

---

## 工作原理

```
主代理识别任务类型
    ↓
选择合适的 Subagent（如 code-reviewer）
    ↓
创建隔离上下文，传递相关文件
    ↓
Subagent 独立执行任务
    ↓
返回结果给主代理
    ↓
主代理整合输出
```

---

## 文件格式规范

```markdown
---
name: agent-name
description: 代理功能描述
tools: Read, Grep, Bash  # 可用工具列表
model: inherit  # 或指定具体模型
---

# Agent 角色定义

具体的角色指令...
```

---

## 与相关概念的关系

- [[Claude Code Skills]] - Skills 是能力模块，Subagents 是执行实体
- [[Claude Code Hooks]] - Hooks 触发事件，Subagents 处理任务
- [[MCP协议与AI万物互联]] - Subagents 可以调用 MCP 工具
- [[AI_Agent与多Agent系统架构全览]] - 多 Agent 协作的理论基础

---

## 配置位置

```
~/.claude/agents/           # 全局代理（所有项目可用）
.claude/agents/             # 项目级代理（当前项目可用）
```

---

## 最佳实践

1. **职责单一** - 每个 Subagent 只负责一个领域
2. **工具限制** - 只授予必要的工具权限
3. **明确触发条件** - 在 description 中清晰描述使用场景
4. **安全审查用只读** - `secure-reviewer` 应限制为 Read 工具

---

## 参考资源

- 官方文档: https://code.claude.com/docs/en/subagents
- 模板来源: [[claude-howto 仓库]]
- 理论基础: [[AI_Agent与多Agent系统架构全览]]

---

**Last Updated**: 2026-06-12
