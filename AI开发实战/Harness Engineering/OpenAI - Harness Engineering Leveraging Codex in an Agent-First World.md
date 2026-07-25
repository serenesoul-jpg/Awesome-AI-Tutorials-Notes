---
title: "Harness Engineering: Leveraging Codex in an Agent-First World"
author: "Ryan Lopopolo (OpenAI Harness team)"
date: "2026-02-11"
source: "https://openai.com/index/harness-engineering/"
tags: [harness-engineering, codex, agent-first, openai]
---

# Harness Engineering: Leveraging Codex in an Agent-First World

> 原文作者：Ryan Lopopolo (OpenAI Harness team)
> 发布日期：2026年2月11日
> 原文链接：https://openai.com/index/harness-engineering/

---

## 核心成果

过去五个月，OpenAI 团队进行了一项革命性实验：**完全由 Codex agent 构建并发布了一个内部产品的 beta 版本，零行人工手写代码**。

该产品目前已有内部日活用户和外部 alpha 测试者。它正常地发布、部署、出问题和修复。唯一的区别是：每一行代码——包括应用逻辑、测试、CI 配置、文档、可观测性配置和内部工具——都是由 Codex 编写的。据估计，完成这项工作所用的时间约为人类所需时间的十分之一。

## 目录

- [Humans at the Helm, Agents at the Wheel](#humans-at-the-helm-agents-at-the-wheel)
- [We Started from an Empty Git Repository](#we-started-from-an-empty-git-repository)
- [Redefining the Engineer's Role](#redefining-the-engineers-role)
- [Making the Application More Readable](#making-the-application-more-readable)
- [We Made Repo Knowledge the System of Record](#we-made-repo-knowledge-the-system-of-record)
- [Agent-Readability Was the Goal](#agent-readability-was-the-goal)
- [Enforcing Architecture & Taste](#enforcing-architecture--taste)
- [Throughput Changed the Merge Philosophy](#throughput-changed-the-merge-philosophy)
- [What "Agent-Generated" Really Means](#what-agent-generated-really-means)
- [Increasing Levels of Autonomy](#increasing-levels-of-autonomy)
- [Entropy and Garbage Collection](#entropy-and-garbage-collection)
- [What We Still Need to Learn](#what-we-still-need-to-learn)

---

## Humans at the Helm, Agents at the Wheel

我们刻意选择了这个约束条件，以迫使自己构建能够将工程速度提升数量级的系统。我们只有几周时间来交付一个最终达到一百万行代码的项目。要做到这一点，我们需要理解：**当软件工程团队的主要工作从编写代码转变为设计环境、澄清意图和构建反馈循环时，什么会发生变化**。

本文分享了我们在使用 agent 团队构建全新产品时的经验（什么出了问题，什么产生了复利效应），以及如何最大化我们唯一的稀缺资源：人类的时间和注意力。

## We Started from an Empty Git Repository

第一个 commit 是在 2025 年 8 月底。

初始脚手架——仓库结构、CI 配置、格式化规则、包管理器设置和应用框架——由 Codex CLI 使用 GPT-5 生成，基于一小套现有模板进行引导。甚至 AGENTS.md 文件（最初指导 agent 如何在仓库中工作）本身也是由 Codex 编写的。

没有预先存在的人类代码来锚定系统。从一开始，这个仓库就是由 agent 塑造的。

五个月后，仓库包含大约一百万行代码，涵盖应用逻辑、基础设施、工具、文档和内部开发者工具。在此期间，一个只有三名工程师的小团队驱动 Codex 打开并合并了约 1500 个 pull request（PR）。这相当于每名工程师每天 3.5 个 PR，而且令人惊讶的是，随着团队发展到今天的七名工程师，产出量还在增加。重要的是，这不是为了产出而产出：该产品有数百名内部用户，包括深度日活用户。

在整个开发过程中，人类从未直接贡献任何代码。这成为团队的核心理念：**no human-written code**。

## Redefining the Engineer's Role

没有手动编码引入了一种不同的工程工作，聚焦于系统、脚手架和杠杆效应。

早期进展比预期慢——不是因为 Codex 缺乏能力，而是因为环境定义不清。Agent 缺乏完成高级目标所需的工具、抽象和内部结构。我们工程团队的主要工作变成了赋能 agent 完成有用的工作。

在实践中，这意味着**深度优先**的工作方式：将更大的目标分解为更小的构建块（设计、代码、审查、测试等），提示 agent 构建这些块，然后用它们解锁更复杂的任务。当某些东西坏了，修复几乎从来不是"再试一次"。由于唯一取得进展的方式是让 Codex 完成工作，人类工程师总是会介入并问："缺少了什么能力，我们如何让这种能力对 agent 既可见又可强制执行？"

人类几乎完全通过提示与系统交互：工程师描述一个任务，运行 agent，让它打开一个 pull request。为了推动 PR 完成，我们指示 Codex 在本地审查自己的更改，在本地和云端请求额外的特定 agent 进行审查，回应任何人类或 agent 的反馈，并循环直到所有 agent 审查者满意（实际上是一个 Ralph Wiggum 循环）。Codex 直接使用我们的标准开发工具（gh、本地脚本和仓库内 skills）来收集上下文，不需要人类复制粘贴到 CLI。

人类可能会审查 pull request，但这不是强制的。随着时间的推移，我们将几乎所有审查工作推到了 agent-to-agent 模式。

## Making the Application More Readable

随着代码产出量增加，瓶颈变成了人类 QA 能力。在人类时间和注意力这个固定约束下，我们努力让 agent 获得更多杠杆效应，方法是让应用 UI、日志和应用指标直接对 Codex 可见。

例如，我们让每个 git worktree 都能启动应用，这样 Codex 可以为每个更改启动并驱动一个实例。我们还将 Chrome DevTools Protocol 接入 agent 运行时，并创建了处理 DOM 快照、截图和导航的 skills。这使得 Codex 能够复现 bug、验证修复，并直接推理 UI 行为。

我们对可观测性工具也做了同样的处理。日志、指标和 trace 通过本地可观测性栈暴露给 Codex，每个 worktree 一个临时实例。Codex 在应用的一个完全隔离版本上工作（包括其日志和指标），任务完成后销毁。Agent 可以用 LogQL 查询日志，用 PromQL 查询指标。有了这些上下文，像"确保服务在 800ms 内启动"或"这些四个关键用户旅程中没有 span 超过 2 秒"这样的提示变成了可执行的。

我们经常看到单个 Codex 运行在一个任务上连续工作六小时或更长时间（通常是在人类睡觉的时候）。

## We Made Repo Knowledge the System of Record

上下文管理是保持 agent 在大型复杂任务上高效工作的最大挑战之一。最早的教训很简单：**给 Codex 一张地图，而不是一本 1000 页的手册**。

我们尝试了"一个巨大的 AGENTS.md"方法。它可预见地失败了：

1. **上下文稀缺**。一个巨大的指令文件会挤占任务、代码和相关文档的空间，导致 agent 要么错过关键约束，要么优化错误的约束。
2. **太多指导等于没有指导**。当一切都是"重要的"时，没有什么是重要的。Agent 陷入局部模式匹配，无法有目的地导航。
3. **它立即腐烂**。巨大的手册变成了过时规则的墓地。Agent 无法分辨什么是真实的，人类停止维护它，文件悄悄地变成了一个诱人的麻烦。
4. **难以验证**。一个单一的大文件不适合机械检查（覆盖率、新鲜度、所有权、交叉链接），所以漂移是不可避免的。

因此，我们没有把 AGENTS.md 当作百科全书，而是把它当作一个**目录**。

仓库的知识存在于一个结构化的 `docs/` 目录中，被视为系统记录。一个简短的 AGENTS.md（约 100 行）被注入上下文，主要作为一张地图，指向其他地方的更深层次真相来源。

```
AGENTS.md
ARCHITECTURE.md
docs/
├── design-docs/
│   ├── index.md
│   ├── core-beliefs.md
│   └── ...
├── exec-plans/
│   ├── active/
│   ├── completed/
│   └── tech-debt-tracker.md
├── generated/
│   └── db-schema.md
├── product-specs/
│   ├── index.md
│   ├── new-user-onboarding.md
│   └── ...
├── references/
│   ├── design-system-reference-llms.txt
│   ├── nixpacks-llms.txt
│   ├── uv-llms.txt
│   └── ...
├── DESIGN.md
├── FRONTEND.md
├── PLANS.md
├── PRODUCT_SENSE.md
├── QUALITY_SCORE.md
├── RELIABILITY.md
└── SECURITY.md
```

设计文档被分类和索引，带有验证状态和一组定义 agent-first 运营原则的核心信念。架构文档提供了领域和包分层的顶层地图。质量文档为每个产品领域和架构层打分，跟踪随时间的差距。

计划被视为一等工件。临时轻量计划用于小更改，而复杂工作记录在带有进度日志和决策的执行计划中，提交到仓库。活跃计划、已完成计划和已知技术债务都被版本化并集中存放，允许 agent 在不依赖外部上下文的情况下操作。

这实现了**渐进式披露**：agent 从一个小的、稳定的入口点开始，并被教导下一步去哪里看，避免一开始就感到不知所措。

我们机械地强制执行这一点。专门的 linter 和 CI 任务验证知识库是最新的、正确交叉链接的、结构健全的。一个定期运行的"文档园丁"agent 扫描过时或不再反映真实代码行为的文档，并打开修复 PR。

## Agent-Readability Was the Goal

随着代码库的发展，Codex 的设计决策框架也在演变。

因为仓库完全由 agent 生成，它首先针对 Codex 的可读性进行了优化。正如一个团队努力让代码对新工程师可导航一样，我们人类工程师的目标是**让 agent 能够直接从仓库本身推断出完整的业务领域**。

从 agent 的角度来看，它在运行时上下文中无法访问的任何东西实际上都不存在。Google Docs、聊天线程或人们头脑中的知识对系统是不可访问的。本地、版本化工件——代码、markdown、schema、可执行计划——是它能看到的一切。

我们了解到，随着时间的推移，我们需要将越来越多的上下文推入仓库。如果一个 Slack 讨论让团队就某个架构模式达成一致，这些知识对 agent 是不可见的——就像三个月后加入的新员工一样——因此是不可读的。

给 Codex 更多上下文意味着组织和暴露正确的信息供 agent 推理，而不是用临时指令淹没它。就像你会用产品原则、工程标准和团队文化（包括 emoji 偏好）来引导新队友一样，向 agent 提供这些信息会产生更一致的输出。

这种框架澄清了许多权衡。我们倾向于选择那些可以被完全内化和在仓库中推理的依赖和抽象。通常被描述为"无聊"的技术往往更容易被 agent 建模，因为它们的可组合性、API 稳定性和在训练数据中的广泛存在。在某些情况下，让 agent 重新实现某个功能的一部分比处理公共库中不透明的上游行为更便宜。例如，我们没有引入一个通用的 p-limit 风格的包，而是实现了我们自己的并发 map helper：它与我们的 OpenTelemetry 仪器紧密集成，有 100% 的测试覆盖率，并且在运行时行为完全符合预期。

将系统的更多部分转化为 agent 可以直接检查、验证和修改的形式增加了杠杆效应——不仅对 Codex，也对在代码库上工作的其他 agent，如 Aardvark。

## Enforcing Architecture & Taste

仅靠文档无法保持完全由 agent 生成的代码库的一致性。通过**在不微观管理实现细节的情况下强制执行不变量**，我们让 agent 快速交付而不破坏基础。

例如，我们要求 Codex 在边界处解析数据形状，但不规定如何做（模型似乎喜欢 Zod，但我们没有指定那个特定的库）。

Agent 在有严格边界和可预测结构的环境中工作得最好，所以我们围绕一个严格的架构模型构建应用。每个业务领域被划分为一组固定的层，有严格验证的依赖方向和一个有限的允许边集。这些约束通过自定义 linter（当然是由 Codex 生成的！）和结构测试来机械强制执行。

在每个业务领域（例如应用设置）中，代码只能"向前"依赖通过一组固定的层（Types → Config → Repo → Service → Runtime → UI）。横切关注点（auth、connectors、telemetry、feature flags）通过单一显式接口进入：Providers。任何其他依赖都被禁止并机械阻止。

这种架构通常你会推迟到有数百名工程师时才采用。对于编码 agent，它是一个早期的先决条件：**使速度成为可能而不产生腐烂或架构漂移的约束**。

在实践中，我们通过自定义 linter 和结构测试加上一小套"品味不变量"来强制执行这些规则。例如，我们静态强制执行结构化日志、schema 和类型的命名约定、文件大小限制和平台特定的可靠性要求。因为 linter 是自定义的，我们编写了将修复指令注入 agent 上下文的错误消息。

在人类优先的工作流中，这些规则可能感觉迂腐或限制性。从 agent 的角度来看，它们变成了乘数：一旦编码，它们就同时应用于所有地方。

同时，我们明确区分了约束重要和不重要的地方。这类似于领导一个大型工程平台组织：**在中心强制执行边界，在本地允许自主性**。你 deeply care about boundaries, correctness, and reproducibility。在这些边界内，你允许团队（或 agent）在表达解决方案方面有极大的自由。

生成的代码并不总是符合人类的风格偏好，这没关系。只要输出是正确的、可维护的、对未来 agent 运行可读的，它就达到了标准。

人类品味持续反馈到系统中。审查评论、重构 PR 和用户面对的错误被捕获为文档更新或直接编码到工具中。当文档不够时，我们将规则提升为代码。

## Throughput Changed the Merge Philosophy

随着 Codex 产出量增加，许多传统工程实践变得适得其反。

仓库在运行时保持最小阻塞的合并要求。PR 是短命的。测试不稳定通常通过后续运行处理，而不是无限期阻塞进展。在一个 agent 产出远超人类注意力的系统中，修复是便宜的，等待是昂贵的。

在低产出环境中，这是不负责任的。在这里，它往往是正确的权衡。

## What "Agent-Generated" Really Means

当我们说代码库是由 Codex agent 生成的时，我们指的是代码库中的一切。

Agent 产生了：
- 产品代码和测试
- CI 配置和发布工具
- 内部开发者工具
- 文档和设计历史
- 评估 harness
- 审查评论和回复
- 管理仓库本身的脚本
- 生产仪表板定义文件

人类保持在循环中，但在比以前更高的抽象层次上工作。我们优先处理工作，将用户反馈转化为验收标准，并验证结果。当 agent 卡住时，我们将其视为一个信号：识别缺少什么（工具、护栏、文档），将其反馈到仓库中，始终通过让 Codex 自己编写修复。

Agent 直接使用我们的标准开发工具。它们拉取审查反馈、进行内联回复、推送更新，并经常压缩和合并自己的 PR。

## Increasing Levels of Autonomy

随着更多开发循环被直接编码到系统中（测试、验证、审查、反馈处理和恢复），仓库最近跨越了一个有意义的阈值：**Codex 可以端到端驱动一个新功能**。

给定一个单一提示，agent 现在可以：
1. 验证代码库的当前状态
2. 复现报告的 bug
3. 录制失败的视频演示
4. 实现修复
5. 通过驱动应用验证修复
6. 录制解决方案的第二个视频演示
7. 打开一个 pull request
8. 回应 agent 和人类反馈
9. 检测和修复构建失败
10. 仅在需要判断时升级给人类
11. 合并更改

这种行为严重依赖于这个仓库的特定结构和工具，不应该假设在没有类似投资的情况下可以泛化（至少现在还不能）。

## Entropy and Garbage Collection

完全 agent 自主也引入了新的问题。Codex 复制仓库中现有的模式，即使是不均匀或次优的模式。随着时间的推移，这不可避免地导致漂移。

最初，人类手动解决这个问题。我们的团队过去在周五有"AI slop 清理"（占一周的 20%）。不出所料，这无法扩展。

相反，我们开始将所谓的"golden rules"直接编码到仓库中，并建立了一个定期清理流程。这些规则是旨在保持代码库对未来 agent 运行可读和一致的意见性机械规则。例如：
1. 我们更喜欢共享工具包而不是临时 helper 函数，以保持不变量集中化；
2. 我们不进行"YOLO 风格"的数据探测；我们验证边界或依赖类型化的 SDK，以免 agent 意外地基于猜测的数据形状构建。

在固定的时间间隔，我们有一组后台 Codex 任务扫描偏差、更新质量分数，并打开有针对性的重构 PR。大多数可以在一分钟内审查和自动合并。

这就像一个垃圾收集器。技术债务就像高息贷款：**持续小额偿还几乎总是比让它复利然后在痛苦的爆发中解决更好**。人类品味被捕获一次，然后在每一行代码上持续强制执行。它还让我们能够每天捕获和修复不良模式，防止它们在代码库中传播数天或数周。

## What We Still Need to Learn

到目前为止，这种方法在 OpenAI 的内部发布和采用中表现良好。为真实用户构建真实产品帮助我们将投资锚定在现实中，并引导我们走向长期可维护性。

我们还不知道的是：**在完全由 agent 生成的系统中，架构一致性如何随时间演变**。我们仍在学习人类判断在哪里增加最大的杠杆效应，以及如何编码这种判断使其产生复利。我们也不知道随着模型能力随时间提升，这个系统将如何演变。

清楚的是：**构建软件仍然需要纪律，但这种纪律现在更多地存在于脚手架中，在代码之外**。保持代码库一致性的工具、抽象和反馈循环越来越重要。

我们现在最困难的挑战集中在设计环境、反馈循环和控制系统，以帮助 agent 实现我们的目标：**大规模构建和维护复杂、可靠的软件**。

随着像 Codex 这样的 agent 承担软件生命周期中更大的份额，这些问题只会变得更加重要。我们希望分享一些早期经验，帮助你思考在哪里投入注意力，以便你可以专注于构建事物。
