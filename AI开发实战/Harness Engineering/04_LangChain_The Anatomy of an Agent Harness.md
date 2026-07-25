---
title: The Anatomy of an Agent Harness
author: Vivek Trivedy
source: https://www.langchain.com/blog/the-anatomy-of-an-agent-harness
date: 2026-03-10
tags: [agent-harness, anatomy, model, langchain]
---

> 原文链接: https://www.langchain.com/blog/the-anatomy-of-an-agent-harness
> 作者: Vivek Trivedy
> 发布日期: 2026-03-10

---

## 核心观点

> **Agent = Model + Harness**

> "The model contains the intelligence and the harness makes that intelligence useful."

> "If you're not the model, you're the harness."

## 什么是 Harness？

Harness 是"除了模型本身之外的每一段代码、配置和执行逻辑"。原始模型不是 agent，但当 harness 赋予它状态、工具执行、反馈循环和可执行约束时，它就变成了 agent。

具体包括：
- System Prompts
- Tools, Skills, MCPs + 它们的描述
- 捆绑基础设施（文件系统、沙盒、浏览器）
- 编排逻辑（子 agent 生成、交接、模型路由）
- 确定性执行的 Hooks/Middleware（压缩、延续、lint 检查）

## 为什么需要 Harness？从模型的视角

模型（主要）接收文本、图像、音频、视频等数据，输出文本。仅此而已。开箱即用，它们无法：

- 在交互间维持持久状态
- 执行代码
- 访问实时知识
- 设置环境并安装包以完成工作

这些都是 **harness 级别的功能**。

## 从期望的 Agent 行为反向推导 Harness 工程

**Harness Engineering 帮助人类注入有用的先验来引导 agent 行为。**

模式：**我们想要的行为（或想要修复的行为）→ 帮助模型实现它的 Harness 设计。**

## 文件系统：持久存储和上下文管理

"We want agents to have durable storage to interface with real data, offload information that doesn't fit in context, and persist work across sessions."

文件系统解锁了：
- Agent 获得工作空间来读取数据、代码和文档
- 工作可以增量添加和卸载，而不是将所有内容保存在上下文中
- **"文件系统是自然的协作表面"** —— 多个 agent 和人类可以通过共享文件协调

## Bash + 代码作为通用工具

"We want agents to autonomously solve problems without humans needing to pre-design every tool."

**Harness 提供 bash 工具，让模型通过编写和执行代码自主解决问题。**

"Bash + code exec is a big step towards giving models a computer and letting them figure out the rest autonomously."

## 沙盒和工具：执行和验证工作

"Agents need an environment with the right defaults so they can safely act, observe results, and make progress."

沙盒给 agent 安全的操作环境：安全、隔离的代码执行。可以允许列表命令并强制执行网络隔离。解锁规模，因为环境可以按需创建。

浏览器、日志、截图和测试运行器等工具给 agent **"自我验证循环，它们可以编写应用代码、运行测试、检查日志和修复错误。"**

## 记忆和搜索：持续学习

"Agents should remember what they've seen and access information that didn't exist when they were trained."

对于记忆，harness 支持像 **AGENTS.md** 这样的标准，在 agent 启动时注入上下文。这是"一种持续学习的形式，agent 在一个会话中持久存储知识，并将该知识注入未来会话。"

对于最新知识：Web Search 和 MCP 工具如 **Context7** 帮助 agent 访问超出知识截止点的信息。

## 对抗上下文腐烂（Context Rot）

"Agent performance shouldn't degrade over the course of work."

**Context Rot** —— "模型在上下文窗口填满时推理和完成任务的能力变差。"

"Harnesses today are largely delivery mechanisms for good context engineering."

策略：
- **Compaction** —— 智能卸载和总结现有上下文
- **Tool call offloading** —— 保留头部和尾部 token，将完整输出卸载到文件系统
- **Skills** —— 渐进式披露，避免在启动时将太多工具加载到上下文中

## 长时程自主执行

"We want agents to complete complex work, autonomously, correctly, over long time horizons."

关键模式：
- **文件系统和 git** 用于跨会话跟踪工作
- **Ralph Loops** —— "一种 harness 模式，通过 hook 拦截模型的退出尝试，并在干净的上下文窗口中重新注入原始 prompt，迫使 agent 继续针对完成目标工作"
- **规划和自我验证** —— 分解目标，通过测试套件或自我评估检查正确性

## Harness 的未来

### 模型训练和 Harness 设计的耦合

"Today's agent products like Claude Code and Codex are post-trained with models and harnesses in the loop."

这创建了一个反馈循环。有用的原语被发现，添加到 harness 中，然后用于训练下一代模型。

副作用：对特定 harness 模式的过拟合。例子：Codex-5.3 的 apply_patch 工具逻辑。

"But this doesn't mean that the best harness for your task is the one a model was post-trained with." Terminal Bench 2.0 例子：Opus 4.6 在 Claude Code 中"得分远低于在其他 harness 中的 Opus 4.6"。之前的博客显示仅通过改变 harness 就从"Top 30 提升到 Top 5"。

### Harness 工程的发展方向

随着模型改进，"harness 中今天存在的一些内容将被吸收到模型中。"但"就像 prompt engineering 今天仍然有价值一样，harness engineering 很可能继续有用。"

正在探索的开放问题：
- "编排数百个 agent 在共享代码库上并行工作"
- "分析自己 trace 以识别和修复 harness 级别失败模式的 agent"
- "为给定任务动态组装正确工具和上下文的 harness，而不是预先配置"
