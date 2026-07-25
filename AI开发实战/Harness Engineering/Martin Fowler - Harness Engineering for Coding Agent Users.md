---
title: "Harness engineering for coding agent users"
author: "Birgitta Böckeler (Thoughtworks)"
date: "2026-04-02"
source: "https://martinfowler.com/articles/harness-engineering.html"
tags: [harness-engineering, coding-agent, guides-and-sensors, feedforward-feedback, computational-inferential]
---

# Harness engineering for coding agent users

> 原文作者：Birgitta Böckeler (Thoughtworks Distinguished Engineer)
> 发布日期：2026年4月2日
> 原文链接：https://martinfowler.com/articles/harness-engineering.html

---

## 核心思想

为了让编码 agent 在较少监督的情况下工作，我们需要增加对其结果的信心。作为软件工程师，我们对 AI 生成的代码有自然的信任障碍——LLM 是非确定性的，它们不了解我们的上下文，它们不真正理解代码，它们用 token 思考。

本文探索了一个心智模型，将上下文工程和 harness 工程中的新兴概念结合起来，以建立这种信任。

## 什么是 Harness（在编码 agent 的 bounded context 中）

术语 harness 已成为一个简写，指 AI agent 中除模型本身之外的所有东西 —— **Agent = Model + Harness**。这是一个非常宽泛的定义，因此值得为常见类别的 agent 缩小范围。

在编码 agent 中，部分 harness 已经内置（例如通过系统提示、或选择的代码检索机制、甚至复杂的编排系统）。但编码 agent 也为我们——它们的用户——提供了许多功能来构建一个专门用于我们的用例和系统的外部 harness。

一个构建良好的外部 harness 服务于两个目标：
1. 增加 agent 第一次就做对的概率
2. 提供一个反馈循环，在人类看到之前尽可能自我纠正

最终它应该减少审查 toil，提高系统质量，并附带减少 token 浪费的好处。

## Feedforward and Feedback（前馈与反馈）

为了 harness 一个编码 agent，我们既预期不想要的输出并试图阻止它们，又放置传感器让 agent 自我纠正：

### Guides（前馈控制 / Feedforward controls）
- 预期 agent 的行为，旨在在 agent 行动之前引导它
- 增加 agent 在第一次尝试中创造好结果的概率

### Sensors（反馈控制 / Feedback controls）
- 在 agent 行动后观察并帮助它自我纠正
- 特别强大的是当它们产生为 LLM 消费优化的信号时，例如包含自我纠正指令的自定义 linter 消息——一种积极的 prompt injection

单独使用，你得到的要么是不断重复同样错误的 agent（仅反馈），要么是编码了规则但从不发现它们是否有效的 agent（仅前馈）。

## Computational vs Inferential（计算型 vs 推理型）

有两种执行类型的 guides 和 sensors：

### Computational（计算型）
- 确定性和快速，由 CPU 运行
- 测试、linter、类型检查器、结构分析
- 运行毫秒到秒；结果可靠

### Inferential（推理型）
- 语义分析、AI 代码审查、"LLM as judge"
- 通常由 GPU 或 NPU 运行
- 更慢更贵；结果更非确定性

计算型 guides 用确定性工具增加好结果的概率。计算型 sensors 足够便宜和快速，可以在每次更改时与 agent 一起运行。推理型控件当然更贵且非确定性，但允许我们既提供丰富的指导，又添加额外的语义判断。尽管有非确定性，当与强大的模型（或更适合手头任务的模型）一起使用时，推理型 sensors 可以特别增加我们的信任。

| 方向 | 计算型/推理型 | 示例实现 |
|------|-------------|---------|
| 编码约定 | 前馈 | 推理型 | AGENTS.md, Skills |
| 如何引导新项目的指令 | 前馈 | 两者 | 带有指令和引导脚本的 Skill |
| 代码修改 | 前馈 | 计算型 | 访问 OpenRewrite recipes 的工具 |
| 结构测试 | 反馈 | 计算型 | 运行 ArchUnit 测试的 pre-commit（或编码 agent）hook |
| 如何审查的指令 | 反馈 | 推理型 | Skills |

## The Steering Loop（转向循环）

人类在这项工作中的作用是**通过迭代 harness 来引导 agent**。每当一个问题发生多次时，前馈和反馈控件应该被改进，使问题在未来发生的可能性降低，甚至防止它发生。

在转向循环中，我们当然也可以使用 AI 来改进 harness。编码 agent 现在使构建更多自定义控件和更多自定义静态分析变得更便宜。Agent 可以帮助编写结构测试、从观察到的模式生成规则草案、搭建自定义 linter，或从代码库考古创建 how-to guides。

## Timing: Keep Quality Left（将质量左移）

持续集成的团队一直面临着根据成本、速度和关键性在开发时间线上分布测试、检查和人类审查的挑战。当你渴望持续交付时，你理想地希望每个 commit 状态都是可部署的。你希望尽可能在通往生产的路径左侧进行检查，因为你越早发现问题，修复它们就越便宜。

### 变更生命周期中的前馈和反馈

- 什么足够快，应该在集成之前甚至 commit 创建之前运行？（例如 linter、快速测试套件、基本代码审查 agent）
- 什么更贵，因此应该只在集成后的管道中运行，除了快速控件的重复？（例如变异测试、可以考虑更大局面的更广泛代码审查）

### 持续漂移和健康传感器

- 什么类型的漂移逐渐积累，应该由在变更生命周期之外持续针对代码库运行的传感器监控？（例如死代码检测、测试覆盖率质量分析、依赖扫描器）
- 什么运行时反馈可以由 agent 监控？（例如让它们寻找退化的 SLO 以提出改进建议，或 AI judges 持续采样响应质量并标记日志异常）

## Regulation Categories（调节类别）

Agent harness 就像一个 cybernetic governor，结合前馈和反馈来将代码库调节到其期望状态。区分期望状态的多个维度是有用的，按 harness 应该调节的内容分类。

### Maintainability Harness（可维护性 Harness）

目前几乎所有例子都是关于调节内部代码质量和可维护性的。这是目前最容易的 harness 类型，因为我们有很多预先存在的工具可以使用。

**计算型 sensors 可靠地捕获结构性内容**：重复代码、圈复杂度、缺失测试覆盖率、架构漂移、风格违规。这些便宜、经过验证且确定性。

**LLM 可以部分解决需要语义判断的问题**：语义重复代码、冗余测试、暴力修复、过度工程化解决方案——但昂贵且概率性。不是每次 commit。

**两者都不能可靠地捕获一些更高影响的问题**：问题误诊、过度工程化和不必要的功能、误解的指令。它们有时会捕获，但不足以减少监督。如果人类没有清楚说明他们想要什么，正确性在任何 sensor 的职权范围之外。

### Architecture Fitness Harness（架构适配 Harness）

这将定义和检查应用架构特性的 guides 和 sensors 分组。基本上是：**Fitness Functions**。

示例：
- 前馈我们的性能要求的 Skills，以及反馈 agent 是否改进或退化它们的性能测试
- 描述更好的可观测性编码约定（如日志标准）的 Skills，以及要求 agent 反思可用日志质量的调试指令

### Behaviour Harness（行为 Harness）

这是房间里的大象——我们如何指导和感知应用是否在功能上按我们需要的方式运行？目前，我看到大多数给予编码 agent 高自主性的人这样做：

- **前馈**：功能规格（从短提示到多文件描述的不同详细程度）
- **反馈**：检查 AI 生成的测试套件是否通过，覆盖率是否合理，有些人甚至用变异测试监控其质量。然后结合手动测试。

这种方法对 AI 生成的测试投入了大量信任，这还不够好。一些同事在 approved fixtures 模式上看到了好结果，但在某些领域比其他领域更容易应用。他们有选择地在适合的地方使用它，它不是测试质量问题的整体答案。

## Harnessability（可 Harness 性）

并非每个代码库都同样适合 harnessing。用强类型语言编写的代码库自然有类型检查作为 sensor；清晰可定义的模块边界允许架构约束规则；像 Spring 这样的框架抽象了 agent 甚至不必担心的细节，因此隐式增加了 agent 成功的机会。没有这些属性，那些控件就无法构建。

> **"Ambient affordances"** — 我的同事 Ned Letcher 用这个词来描述使环境更可 harness 的 agent 环境属性："环境本身的结构属性，使其对在其中操作的 agent 可读、可导航和可处理。"

这在绿地与遗留项目中表现不同。绿地团队可以从第一天起就将可 harness 性烘焙进去——技术决策和架构选择决定了代码库的可治理性。遗留团队，特别是积累了大量技术债务的应用，面临更难的问题：harness 在最需要的地方最难构建。

## Harness Templates（Harness 模板）

大多数企业有几种常见的服务拓扑覆盖 80% 的需求——暴露 API 的业务服务、事件处理服务、数据仪表板。在许多成熟的工程组织中，这些拓扑已经编码在服务模板中。这些可能会演变为未来的 harness 模板：**一组 guides 和 sensors，将编码 agent 约束到拓扑的结构、约定和技术栈**。团队可能会开始部分基于哪些 harness 已经可用来选择技术栈和结构。

> **Ashby's Law of Requisite Variety**：调节器必须至少具有与它调节的系统一样多的多样性，它只能调节它有模型的东西。基于 LLM 的编码 agent 可以产生几乎任何东西，但承诺一个拓扑缩小了那个空间，使全面的 harness 更可实现。定义拓扑是一种减少多样性的举措。

## The Role of the Human（人类的角色）

作为人类开发者，我们将我们的技能和经验作为隐式 harness 带到每个代码库。我们吸收了约定和良好实践，我们感受到了复杂性的认知痛苦，我们知道我们的名字在 commit 上。我们还携带组织对齐——意识到团队试图实现什么，哪些技术债务因业务原因被容忍，以及"好"在这个特定上下文中是什么样子。我们以小的步骤和我们人类的速度前进，这为那种经验被触发和应用创造了思考空间。

编码 agent 没有这些：没有社会问责，没有对 300 行函数的审美厌恶，没有"我们这里不这样做"的直觉，没有组织记忆。它不知道哪个约定是 load-bearing 哪个只是习惯，或者技术上正确的解决方案是否适合团队试图做的事情。

**Harnesses 是试图外化和明确人类开发者经验带来的东西，但它只能走这么远。** 构建一个连贯的 guides、sensors 和自我纠正循环系统是昂贵的，所以我们必须有一个明确的目标来优先处理：**一个好的 harness 不应该必然旨在完全消除人类输入，而是将人类输入引导到最重要的地方。**

## A Starting Point - and Open Questions（起点和开放问题）

这里提出的心智模型描述了已经在实践中发生的技术，并帮助框定关于我们仍然需要弄清楚什么的讨论。它的目标是将对话提升到功能层面之上——从 skills 和 MCP servers 到我们如何战略性地设计一个控制系统，让我们对 agent 产生的东西有真正的信心。

### 当前 discourse 中的 harness 相关示例

- OpenAI 团队记录了他们的 harness 是什么样的：分层架构由自定义 linter 和结构测试强制执行，以及定期扫描漂移并让 agent 建议修复的"垃圾收集"。他们的结论："我们现在最困难的挑战集中在设计环境、反馈循环和控制系统。"
- Stripe 关于他们 minions 的文章描述了像基于启发式运行相关 linter 的 pre-push hooks，他们强调"将反馈左移"的重要性，以及他们的"blueprints"展示了如何将反馈 sensors 集成到 agent 工作流中。
- 变异和结构测试是计算型反馈传感器的例子，过去被低估，但现在正在复兴。
- 开发者之间关于在编码 agent 中集成 LSPs 和代码智能的讨论增加，计算型前馈 guides 的例子。
- Thoughtworks 团队关于用计算型和推理型 sensors 解决架构漂移的故事，例如用 agent 和自定义 linter 混合提高 API 质量，或用"janitor army"提高代码质量。

### 仍然有很多需要弄清楚

不仅仅是已经提到的行为 harness。我们如何保持 harness 在增长时的一致性，guides 和 sensors 同步，不相互矛盾？当指令和反馈信号指向不同方向时，我们能信任 agent 做出明智的权衡多远？如果 sensors 从不触发，那是高质量的征兆还是检测机制不足的征兆？我们需要一种评估 harness 覆盖率和质量的方法，类似于代码覆盖率和变异测试对测试所做的。前馈和反馈控件目前分散在交付步骤中，有真正的潜力开发帮助配置、同步和推理它们作为系统的工具。构建这个外部 harness 正在成为一个持续的工程实践，而不是一次性配置。

---

## Acknowledgements

Big thanks to the Doppler team for the engaging discussion at our last technology radar meeting, in particular Kief Morris for bringing up cybernetics. Thanks to Ned Letcher, Chris Ford and Ben O'Mahoney for the conversations about what a harness even is, and to Matteo Vaccari for his insights on the behaviour harness.

GenAI (Claude and Claude Code) was used for research, pulling in relevant ideas from existing notes, and polishing the language.

## Significant Revisions

- 02 April 2026: 发布完整文章，包括引入 guides、sensors、计算型和推理型元素，以及 harness templates
- 17 February 2026: 发布关于 Harness Engineering 的初始 memo
