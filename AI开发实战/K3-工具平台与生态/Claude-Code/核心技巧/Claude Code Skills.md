---
type: note
area: AI-Dev
tags: [claude-code, skills, automation]
date: 2026-06-12
---

# Claude Code Skills 完全指南

up: [[02_AREAS/AI开发/K3-工具平台与生态/Claude-Code/核心技巧/Claude Code的用法]]

---

## 什么是 Skills

Skills 是 [[Claude Code]] 中的可复用、自动调用的能力模块。当 Claude 识别到相关场景时，会自动读取并应用 Skill 中的指令。

与 [[Claude Code Slash Commands|Slash Commands]] 的区别：
- **Skills**: 自动识别场景并调用，无需用户显式触发
- **Commands**: 需要用户输入 `/命令名` 手动触发

---

## 已安装的 Skills（94个）

### 核心开发类
- `code-review-specialist` - 代码审查专家
- `test-driven-development` - 测试驱动开发
- `systematic-debugging` - 系统调试
- `verification-before-completion` - 完成前验证

### 设计类
- `taste-skill` / `taste-skill-v1` - 前端设计
- `brandkit` - 品牌套件
- `impeccable` - 设计优化
- `ui-design-brain` / `ui-ux-pro-max` - UI/UX 设计

### 飞书生态类
- `lark-*` 系列（20+ skills）- 飞书各模块操作

### Cloudflare 类
- `cloudflare` / `wrangler` / `workers-best-practices`
- `durable-objects` / `turnstile-spin`

### 其他
- `graphify` - 知识图谱
- `bookmark-manager` - 书签管理
- `ppt-generator-pro` - PPT 生成
- `mcm-icm-automation` - 美赛论文自动化

---

## 文件格式规范

```markdown
---
name: skill-name
description: 功能描述。Use when...（触发条件）
---

# Skill 标题

具体指令...

## 参考文件

- `templates/checklist.md` - 检查清单
- `scripts/analyze.py` - 分析脚本
```

---

## 工作原理

```
用户输入提示
    ↓
Claude 分析提示内容
    ↓
匹配相关 Skill（基于 description 中的触发条件）
    ↓
读取 SKILL.md 和关联文件
    ↓
按照 Skill 指令处理任务
    ↓
返回结果
```

---

## 配置位置

```
~/.claude/skills/              # 全局 skills（所有项目）
.claude/skills/                # 项目级 skills（当前项目）
```

---

## 与相关概念的关系

- [[Claude Code Subagents]] - Skills 可以定义组件级 hooks
- [[Claude Code Hooks]] - Skills frontmatter 可包含 hooks 配置
- [[Claude Code Slash Commands]] - Skills 自动触发，Commands 手动触发
- [[Claude Code MCP]] - Skills 可以调用 MCP 工具

---

## 最佳实践

1. **触发条件明确** - 在 description 中清晰描述 `Use when...`
2. **文件组织** - 使用 `templates/` 和 `scripts/` 子目录
3. **避免冲突** - 确保触发条件不与其他 Skill 重叠
4. **版本控制** - 将自定义 Skills 纳入 Git 管理

---

## 参考资源

- 官方文档: https://code.claude.com/docs/en/skills
- 模板来源: [[claude-howto 仓库]]
- 相关概念: [[Claude Code 功能全景图]]

---

**Last Updated**: 2026-06-12
