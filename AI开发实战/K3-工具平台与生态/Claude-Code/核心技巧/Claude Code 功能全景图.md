---
type: note
area: AI-Dev
tags: [claude-code, overview, reference]
date: 2026-06-12
---

# Claude Code 功能全景图

up: [[02_AREAS/AI开发/K3-工具平台与生态/Claude-Code/核心技巧/Claude Code的用法]]

---

## 核心功能矩阵

| 功能 | 触发方式 | 持久性 | 最佳场景 |
|------|----------|--------|----------|
| **[[Claude Code Slash Commands\|Slash Commands]]** | 手动 (`/cmd`) | 会话级 | 快速快捷方式 |
| **[[Claude Code Skills\|Skills]]** | 自动识别 | 文件系统 | 自动化工作流 |
| **[[Claude Code Subagents\|Subagents]]** | 自动委派 | 隔离上下文 | 任务分发 |
| **[[Claude Code MCP\|MCP]]** | 自动查询 | 实时 | 外部数据访问 |
| **[[Claude Code Hooks\|Hooks]]** | 事件触发 | 配置级 | 自动化与验证 |
| **Plugins** | 一键安装 | 全部功能 | 完整解决方案 |
| **Checkpoints** | 手动/自动 | 会话级 | 安全实验 |
| **Planning Mode** | 手动/自动 | 计划阶段 | 复杂实现 |
| **Background Tasks** | 手动 | 任务期间 | 长时运行 |

---

## 功能组合工作流

### 1. 自动化代码审查
```
用户: /review-pr
    ↓
Slash Command 触发
    ↓
加载项目 Memory（编码标准）
    ↓
通过 MCP 获取 GitHub PR 数据
    ↓
委派给 code-reviewer Subagent
    ↓
委派给 test-engineer Subagent
    ↓
Hook: PostToolUse 执行安全检查
    ↓
综合结果返回
```

### 2. 文档自动生成
```
用户: "生成 auth 模块的 API 文档"
    ↓
Skills: doc-generator 自动识别
    ↓
委派给 documentation-writer Subagent
    ↓
使用 MCP 读取代码结构
    ↓
Hook: 格式化输出
    ↓
生成完整文档
```

### 3. 安全审计
```
用户: 提交代码
    ↓
Hook: PreToolUse 验证 Bash 命令
    ↓
Hook: PostToolUse 扫描敏感信息
    ↓
Subagent: secure-reviewer 只读审查
    ↓
发现问题则阻止提交
```

---

## 配置层级

```
~/.claude/                    # 全局配置
├── settings.json            # 用户设置
├── CLAUDE.md               # 个人记忆
├── skills/                 # 全局 Skills
├── hooks/                  # 全局 Hooks
├── commands/               # 全局 Commands
└── agents/                 # 全局 Subagents

./.claude/                    # 项目配置
├── settings.json           # 项目设置
├── CLAUDE.md              # 项目记忆
├── skills/                # 项目 Skills
└── commands/              # 项目 Commands
```

---

## 学习路径

| 阶段 | 功能 | 时间 | 优先级 |
|------|------|------|--------|
| 入门 | [[Claude Code Slash Commands\|Slash Commands]] | 30min | ⭐⭐⭐ |
| 入门 | Memory / [[CLAUDE.md\|CLAUDE.md]] | 45min | ⭐⭐⭐ |
| 中级 | [[Claude Code Skills\|Skills]] | 1h | ⭐⭐⭐ |
| 中级 | [[Claude Code Hooks\|Hooks]] | 1h | ⭐⭐ |
| 中级 | [[Claude Code MCP\|MCP]] | 1h | ⭐⭐ |
| 高级 | [[Claude Code Subagents\|Subagents]] | 1.5h | ⭐⭐ |
| 高级 | Plugins / Checkpoints | 2h | ⭐ |

---

## 参考资源

- 官方文档: https://code.claude.com/docs/en/overview
- 教程仓库: [[claude-howto 仓库]]
- 更新日志: https://code.claude.com/docs/en/changelog

---

**Last Updated**: 2026-06-12
