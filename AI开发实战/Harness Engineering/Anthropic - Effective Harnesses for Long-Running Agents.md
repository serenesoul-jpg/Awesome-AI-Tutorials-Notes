---
title: "Effective harnesses for long-running agents"
author: "Justin Young (Anthropic)"
date: "2025-11-26"
source: "https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents"
tags: [harness-engineering, long-running-agents, anthropic, initializer-agent, coding-agent]
---

# Effective harnesses for long-running agents

> 原文作者：Justin Young (Anthropic)
> 发布日期：2025年11月26日
> 原文链接：https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents

---

## 核心问题

**长运行 agent 的核心挑战是它们必须在离散的会话中工作，每个新会话开始时对之前发生的事情没有记忆。**

## 双重解决方案

Anthropic 开发了一个两部分解决方案：

### 1. Initializer Agent（初始化 Agent）

- 创建 `init.sh`、`claude-progress.txt` 和初始 git commit
- 将产品规格分解为任务列表
- 设置环境，使后续 agent 能够立即开始工作

### 2. Coding Agent（编码 Agent）

- 每次会话进行增量式进展
- 结构化更新，将上下文传递给下一个会话
- 一次实现一个功能

## 功能列表示例 (JSON)

```json
{
  "category": "functional",
  "description": "New chat button creates a fresh conversation",
  "steps": [
    "Navigate to main interface",
    "Click the 'New Chat' button",
    "Verify a new conversation is created",
    "Check that chat area shows welcome state",
    "Verify conversation appears in sidebar"
  ],
  "passes": false
}
```

## 典型会话开始流程

```
[Assistant] I'll start by getting my bearings...
[Tool Use] <bash - pwd>
[Tool Use] <read - claude-progress.txt>
[Tool Use] <read - feature_list.json>
[Assistant] Let me check the git log...
[Tool Use] <bash - git log --oneline -20>
```

## 失败模式与解决方案

| 问题 | Initializer 解决方案 | Coding Agent 解决方案 |
|------|-------------------|----------------------|
| 过早宣布胜利 | 功能列表文件 | 读取功能列表，选择一个功能 |
| 留下有 bug 的环境 | Git 仓库 + 进度笔记 | 读取日志，编码前测试，之后提交 |
| 过早标记功能完成 | 功能列表文件 | 通过仔细测试自我验证 |
| 花时间理解应用 | 编写 `init.sh` 脚本 | 会话开始时读取 `init.sh` |

## 测试方法

- 使用 Puppeteer MCP 进行浏览器自动化
- 注意："Claude 无法通过 Puppeteer MCP 看到浏览器原生 alert 弹窗"

## 未来工作

尚不清楚是单一通用 purpose agent 还是多 agent 架构（测试 agent、QA agent、清理 agent）表现更好。
