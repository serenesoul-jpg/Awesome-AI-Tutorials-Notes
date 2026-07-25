---
title: Effective Harnesses for Long-Running Agents
author: Justin Young
source: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
date: 2025-11-26
tags: [harness, long-running-agents, initializer, coding-agent, anthropic]
---

> 原文链接: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
> 作者: Justin Young
> 发布日期: 2025-11-26

---

## 核心问题

**长运行 agent 的核心挑战是它们必须在离散的会话中工作，每个新会话开始时对之前发生的事情没有任何记忆。**

## 双重解决方案

### 1. Initializer Agent（初始化器 Agent）

创建以下文件：
- `init.sh` - 环境初始化脚本
- `claude-progress.txt` - 进度跟踪文件
- 初始 git commit

### 2. Coding Agent（编码 Agent）

进行增量式进展，带有结构化更新。

## Feature List 示例（JSON）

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

## 典型会话启动流程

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
|------|---------------------|----------------------|
| 过早宣布胜利 | Feature list 文件 | 读取 feature list，选择一个功能 |
| 留下有 bug 的环境 | Git repo + 进度笔记 | 读取日志，编码前测试，编码后提交 |
| 过早标记功能完成 | Feature list 文件 | 通过仔细测试自我验证 |
| 花时间理解应用 | 编写 `init.sh` 脚本 | 会话开始时读取 `init.sh` |

## 测试

- 使用 Puppeteer MCP 进行浏览器自动化
- 注意："Claude 无法通过 Puppeteer MCP 看到浏览器原生 alert 弹窗"

## 未来工作

尚不清楚是单一通用 purpose agent 还是多 agent 架构（测试 agent、QA agent、清理 agent）表现更好。
