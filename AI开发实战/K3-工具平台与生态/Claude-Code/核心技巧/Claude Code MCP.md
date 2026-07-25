---
type: note
area: AI-Dev
tags: [claude-code, mcp, protocol]
date: 2026-06-12
---

# Claude Code MCP 完全指南

up: [[02_AREAS/AI开发/K3-工具平台与生态/Claude-Code/核心技巧/Claude Code的用法]]

---

## 什么是 MCP

MCP（Model Context Protocol）是 [[Claude Code]] 中用于访问外部工具和 API 的协议。它允许 Claude 与外部系统交互，如 GitHub、数据库、文件系统等。

与 [[Claude Code Skills|Skills]] 的区别：
- **MCP**: 连接外部实时数据和工具
- **Skills**: 内部能力模块，基于文本指令

---

## 已配置的 MCP Servers

| Server | 功能 | 状态 |
|--------|------|------|
| `search-global` | 全球搜索引擎 | 已配置 |
| `search-china` | 中国搜索引擎 | 已配置 |
| `figma` | Figma 设计工具 | 已配置 |
| `pencil` | Pencil 设计编辑器 | 已配置 |

---

## 工作原理

```
用户请求（如"搜索最新新闻"）
    ↓
Claude 识别需要外部数据
    ↓
调用 MCP Server（如 search-global）
    ↓
MCP Server 执行实际搜索
    ↓
返回结构化数据给 Claude
    ↓
Claude 整合并回复用户
```

---

## 配置方式

### 1. CLI 添加
```bash
claude mcp add github -- npx -y @modelcontextprotocol/server-github
```

### 2. 配置文件
```json
// ~/.claude/settings.json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "your_token"
      }
    }
  }
}
```

---

## MCP 工具调用格式

```
mcp__<server>__<tool>

示例:
- mcp__search-global__search
- mcp__figma__get_design_context
- mcp__pencil__batch_design
```

---

## 与相关概念的关系

- [[Claude Code Hooks]] - Hooks 可以调用 MCP 工具（`mcp_tool` 类型）
- [[Claude Code Subagents]] - Subagents 可以使用 MCP 工具
- [[Claude Code Skills]] - Skills 可以触发 MCP 调用
- [[MCP协议与AI万物互联]] - MCP 协议的通用理论

---

## 最佳实践

1. **环境变量管理** - 使用 `env` 配置敏感信息，不硬编码
2. **权限控制** - 使用 Hooks 的 `PermissionRequest` 事件控制 MCP 调用
3. **错误处理** - MCP 调用失败时优雅降级
4. **性能考虑** - 避免频繁调用外部 API

---

## 参考资源

- 官方文档: https://modelcontextprotocol.io
- 协议规范: [[MCP协议与AI万物互联]]
- 模板来源: [[claude-howto 仓库]]

---

**Last Updated**: 2026-06-12
