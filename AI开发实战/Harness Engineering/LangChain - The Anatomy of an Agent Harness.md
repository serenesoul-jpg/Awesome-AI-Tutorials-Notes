---
title: "The Anatomy of an Agent Harness"
author: "Vivek Trivedy (LangChain)"
date: "2026-03-10"
source: "https://www.langchain.com/blog/the-anatomy-of-an-agent-harness"
tags: [harness-engineering, agent-harness, langchain, model-plus-harness]
---

# The Anatomy of an Agent Harness

> 原文作者：Vivek Trivedy (LangChain)
> 发布日期：2026年3月10日
> 原文链接：https://www.langchain.com/blog/the-anatomy-of-an-agent-harness

---

## 核心观点

> **"Agent = Model + Harness. Harness engineering is how we build systems around models to turn them into work engines. The model contains the intelligence and the harness makes that intelligence useful."**

> **"If you're not the model, you're the harness."**

## 什么是 Harness？

A harness 是"不是模型本身的所有代码、配置和执行逻辑"。一个原始模型不是 agent。但当 harness 赋予它状态、工具执行、反馈循环和可强制执行约束时，它就变成了一个 agent。

具体而言，harness 包括：
- **System Prompts**
- **Tools, Skills, MCPs** + 它们的描述
- **Bundled Infrastructure**（文件系统、沙盒、浏览器）
- **Orchestration Logic**（子 agent 生成、交接、模型路由）
- **Hooks/Middleware** 用于确定性执行（compaction、continuation、lint 检查）

## 为什么需要 Harness（从模型的角度）

模型（主要）接收文本、图像、音频、视频等数据，并输出文本。仅此而已。开箱即用，它们不能：
- 在交互之间维护持久状态
- 执行代码
- 访问实时知识
- 设置环境并安装包以完成工作

这些都是 **harness 级别的功能**。

## 从期望的 Agent 行为反向推导 Harness 工程

**Harness Engineering 帮助人类注入有用的先验来指导 agent 行为。**

模式：**我们想要的行为（或想要修复的）→ 帮助模型实现这一点的 Harness 设计。**

## 文件系统：持久存储和上下文管理

"我们希望 agent 拥有持久存储来与真实数据交互，卸载不适合上下文的信息，并在会话之间持久化工作。"

文件系统解锁了：
- Agent 获得一个工作空间来读取数据、代码和文档
- 工作可以增量添加和卸载，而不是将所有内容保存在上下文中
- "文件系统是一个自然的协作表面"——多个 agent 和人类可以通过共享文件协调

## Bash + 代码作为通用工具

"我们希望 agent 自主解决问题，而不需要人类预先设计每个工具。"

**Bash + 代码执行是向模型提供计算机并让它自主解决其余问题的重要一步。**

## 沙盒和工具来执行和验证工作

"Agent 需要一个具有正确默认设置的环境，以便安全地行动、观察结果并取得进展。"

沙盒给 agent 安全的操作环境：安全、隔离的代码执行。可以允许列表命令并强制执行网络隔离。解锁规模，因为环境可以按需创建。

浏览器、日志、截图和测试运行器等工具给 agent "自我验证循环，它们可以编写应用代码、运行测试、检查日志和修复错误。"

## 记忆和搜索用于持续学习

"Agent 应该记住它们看到的内容，并访问在训练时不存在的信息。"

对于记忆，harness 支持像 **AGENTS.md** 这样的标准，这些在 agent 启动时注入上下文。这是"一种持续学习形式，agent 从一个会话中持久存储知识，并将该知识注入未来会话。"

对于最新知识：Web Search 和像 **Context7** 这样的 MCP 工具帮助 agent 访问知识截止日期之外的信息。

## 对抗上下文腐烂 (Context Rot)

"Agent 性能不应该在工作过程中下降。"

**Context Rot** — "随着上下文窗口填满，模型在推理和完成任务方面变得更差。"

"今天的 harness 在很大程度上是良好上下文工程的交付机制。"

策略：
- **Compaction** — 智能卸载和总结现有上下文
- **Tool call offloading** — 保留头部和尾部 token，将完整输出卸载到文件系统
- **Skills** — 渐进式披露，避免在启动时将太多工具加载到上下文中

## 长时程自主执行

"我们希望 agent 自主、正确地在长时间范围内完成复杂工作。"

关键模式：
- **文件系统和 git** 用于跨会话跟踪工作
- **Ralph Loops** — "一种 harness 模式，通过 hook 拦截模型的退出尝试，并在干净的上下文窗口中重新注入原始提示，迫使 agent 继续其工作以达到完成目标"
- **规划和自我验证** — 分解目标，通过测试套件或自我评估检查正确性

## Harness 的未来

### 模型训练和 Harness 设计的耦合

"今天的 agent 产品如 Claude Code 和 Codex 是在模型和 harness 在循环中的情况下进行后训练的。"

"这创造了一个反馈循环。有用的原语被发现，添加到 harness 中，然后用于训练下一代模型。"

副作用：对特定 harness 模式的过拟合。例子：Codex-5.3 的 apply_patch 工具逻辑。

"但这并不意味着你任务的最佳 harness 是模型被后训练的那个 harness。" Terminal Bench 2.0 的例子：Claude Code 中的 Opus 4.6 "得分远低于其他 harness 中的 Opus 4.6。" 之前的博客展示了"仅通过改变 harness 就将 Terminal Bench 2.0 从 Top 30 提升到 Top 5。"

### Harness 工程的发展方向

随着模型改进，"今天存在于 harness 中的一些东西将被吸收到模型中。"但"就像 prompt engineering 今天仍然有价值一样，harness engineering 很可能继续有用。"

正在探索的开放问题：
- "编排数百个 agent 在共享代码库上并行工作"
- "分析自己 trace 以识别和修复 harness 级别失败模式的 agent"
- "为给定任务动态组装正确工具和上下文的 harness，而不是预先配置的"

> "The model contains the intelligence and the harness is the system that makes that intelligence useful."
