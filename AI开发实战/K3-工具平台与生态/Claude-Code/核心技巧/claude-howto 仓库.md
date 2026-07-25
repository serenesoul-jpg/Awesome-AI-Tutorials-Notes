---
type: note
area: AI-Dev
tags: [claude-code, reference, tutorial]
date: 2026-06-12
---

# claude-howto 仓库

up: [[02_AREAS/AI开发/K3-工具平台与生态/Claude-Code/核心技巧/Claude Code 功能全景图]]

---

## 仓库信息

- **来源**: https://github.com/luongnv89/claude-howto
- **性质**: 社区驱动的 Claude Code 教程仓库
- **版本**: v2.1.160 (2026年6月)
- **协议**: MIT

---

## 内容结构

| 目录 | 内容 | 对应概念 |
|------|------|----------|
| `01-slash-commands/` | Slash Commands 模板 | [[Claude Code Slash Commands]] |
| `02-memory/` | CLAUDE.md 模板 | [[CLAUDE.md]] |
| `03-skills/` | Skills 模板 | [[Claude Code Skills]] |
| `04-subagents/` | Subagents 模板 | [[Claude Code Subagents]] |
| `05-mcp/` | MCP 配置示例 | [[Claude Code MCP]] |
| `06-hooks/` | Hooks 脚本示例 | [[Claude Code Hooks]] |
| `07-plugins/` | 插件包 | Plugins |
| `08-checkpoints/` | 检查点使用指南 | Checkpoints |
| `09-advanced-features/` | 高级功能配置 | Advanced Features |
| `10-cli/` | CLI 参考 | CLI Reference |

---

## 已整合到本地配置的内容

### Slash Commands（4个）
- `optimize.md` → `~/.claude/commands/optimize.md`
- `pr.md` → `~/.claude/commands/pr.md`
- `commit.md` → `~/.claude/commands/commit.md`
- `generate-api-docs.md` → `~/.claude/commands/generate-api-docs.md`

### Subagents（4个）
- `code-reviewer.md` → `~/.claude/agents/code-reviewer.md`
- `test-engineer.md` → `~/.claude/agents/test-engineer.md`
- `documentation-writer.md` → `~/.claude/agents/documentation-writer.md`
- `secure-reviewer.md` → `~/.claude/agents/secure-reviewer.md`

---

## 知识库文档

以下文档基于该仓库内容创建：

- [[Claude Code Slash Commands]] - Slash Commands 指南
- [[Claude Code Subagents]] - Subagents 指南
- [[Claude Code Hooks]] - Hooks 指南
- [[Claude Code Skills]] - Skills 指南
- [[Claude Code MCP]] - MCP 指南
- [[Claude Code 功能全景图]] - 功能总览

---

## 使用建议

1. **定期同步** - 仓库随 Claude Code 版本更新，建议每季度检查更新
2. **选择性整合** - 根据实际需求选择模板，避免配置过载
3. **本地定制** - 将模板调整为符合个人/团队工作流

---

**Last Updated**: 2026-06-12
