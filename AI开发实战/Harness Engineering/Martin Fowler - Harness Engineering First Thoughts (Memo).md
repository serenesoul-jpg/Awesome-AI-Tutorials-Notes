---
title: "Harness Engineering - first thoughts"
author: "Birgitta Böckeler (Thoughtworks)"
date: "2026-02-17"
source: "https://martinfowler.com/articles/exploring-gen-ai/harness-engineering-memo.html"
tags: [harness-engineering, first-thoughts, memo, openai, context-engineering, architectural-constraints]
---

# Harness Engineering - first thoughts

> 原文作者：Birgitta Böckeler (Thoughtworks Distinguished Engineer)
> 发布日期：2026年2月17日
> 原文链接：https://martinfowler.com/articles/exploring-gen-ai/harness-engineering-memo.html

> **注意：这是一篇早期 memo，作者后来写了更完整的文章。详见 [Harness engineering for coding agent users](./Martin%20Fowler%20-%20Harness%20Engineering%20for%20Coding%20Agent%20Users.md)。**

---

## 引言

自写这篇 memo 以来，我有时间进一步分析这个话题，并写了一篇[更深思熟虑的文章描述 Harness Engineering](https://martinfowler.com/articles/harness-engineering.html)。这篇文章将 harness 的元素框定为 guides 和 sensors，可以是计算型或推理型的。Harness 模板允许我们在更大的软件组织中分享共同的 guides 和 sensors。Harnesses 试图外化和明确人类开发者经验带来的东西，但它们只能走这么远。一个好的 harness 不应该必然旨在完全消除人类输入，而是将人类输入引导到最重要的地方。

## OpenAI 的文章

读到 [OpenAI 最近关于 "Harness engineering" 的文章](https://openai.com/index/harness-engineering/)非常有趣，它描述了一个团队如何使用"零手动输入代码"作为强制函数，构建了一个 harness 用于用 AI agent 维护大型应用。5 个月后，他们构建了一个真实的产品，现在超过 100 万行代码。

这篇文章的标题是"Harness engineering: leveraging Codex in an agent-first world"，但正文中只提到"harness"一次。也许这个术语是受 [Mitchell Hashimoto 最近的博客文章](https://mitchellh.com/writing/my-ai-adoption-journey#step-5-engineer-the-harness)启发后补充的。无论如何，我喜欢"harness"这个词来描述我们可以用来约束 AI agent 的工具和实践。

OpenAI 团队的 harness 组件混合了确定性和基于 LLM 的方法，跨越 3 个类别（基于我的解释分组）：

### 1. Context engineering（上下文工程）
- 代码库中持续增强的知识库
- Agent 访问动态上下文，如可观测性数据和浏览器导航

### 2. Architectural constraints（架构约束）
- 不仅由基于 LLM 的 agent 监控，还由确定性自定义 linter 和结构测试监控

### 3. "Garbage collection"（垃圾收集）
- 定期运行的 agent，查找文档中的不一致或架构约束的违反，对抗熵和衰减

他们还强调了这是如何迭代的："当 agent 挣扎时，我们将其视为一个信号：识别缺少什么——工具、护栏、文档——并将其反馈到仓库中，始终通过让 Codex 自己编写修复。"

所有描述的措施都聚焦于增加长期内部质量和可维护性。我在文章中缺少的是功能和行为的验证。

## 思考

### Harnesses - 未来的服务模板？

大多数组织只有两三个主要技术栈——不是每个应用都是自己的雪花。这篇文章让我想象一个未来，团队从一组 harness 中选择常见的应用拓扑来开始。这唤起了今天的服务模板，帮助团队在"golden path"上实例化新服务。Harness——带有自定义 linter、结构测试、基本上下文和知识文档，以及额外的上下文提供者——会成为新的服务模板吗？团队会将它们作为起点，然后随着时间的推移为应用的特定需求塑造它们吗？

### 运行时必须被约束以获得更多 AI 自主性？

很多早期和当前的 AI 编码炒作假设 LLM 会给我们目标运行时的无限灵活性。用任何语言、任何模式生成，不受约束——LLM 会搞定的。但对于可维护的、大规模的、我们可以信任的 AI 生成代码，某些东西必须让步。

所描述的 harness 表明，增加信任和可靠性需要**约束解决方案空间**：特定的架构模式、强制边界、标准化结构。这意味着放弃一些"生成任何东西"的灵活性，以换取提示、规则和充满技术细节的 harness。

### 技术栈和拓扑的趋同？

随着编码变得 less about typing code and more about steering its generation，AI 可能会推动我们走向更少的技术栈。框架和 SDK 的可用性仍然重要——我们反复看到对人类好的东西对 AI 也好。但开发者的品味在那么详细的层面上会 matter less。接口中的小低效和特殊性会 less annoying，因为我们不直接处理它们。我们可能会选择有良好 harness 可用的栈，并优先考虑"AI-friendliness"。

这可能不仅适用于技术栈，也适用于代码库结构和拓扑。我们可能会默认选择更容易用 AI 维护的结构，因为它们更容易 harness。OpenAI 团队讨论了架构刚性和强制执行规则。我能看到的主要关注领域是保持数据结构稳定和定义及强制执行模块边界。

### 两个未来世界：Pre-AI vs Post-AI 应用维护？

假设我们开发了良好的 harnessing 技术，将 AI 自主性调到 9 并增加我们对结果的信心。哪些技术可以应用于现有应用，哪些只有在从头开始用 harness 构建时才有效？

对于较老的代码库，我们需要考虑 retrofitting a harness 是否值得努力。AI 可以帮助我们更快地做这件事，但这些应用往往如此非标准化且充满熵，可能不值得。这让我想起在一个从未有过静态代码分析工具的代码库上运行它，然后淹没在警报中。

### What's your harness today?

这个团队花了 5 个月时间构建他们的 harness，表明这不是你可以快速跳入获得结果的东西。但反思一下你今天的 harness 是什么是值得的。你有 pre-commit hook 吗？里面有什么？你有自定义 linter 的想法吗？你想对代码库施加什么架构约束？你尝试过像 ArchUnit 这样的结构测试框架吗？

### Final thoughts

不出所料，他们所描述的听起来比仅仅生成和维护一堆 Markdown 规则文件要 work 得多。他们为 harness 的确定性部分构建了广泛的工具。他们的上下文工程不仅涉及策划知识库，还涉及重要的设计工作——代码设计本身是上下文的巨大组成部分。

OpenAI 团队说："我们现在最困难的挑战集中在设计环境、反馈循环和控制系统。"这让我想起 [Chad Fowler 最近的关于 "Relocating Rigor" 的文章](https://aicoding.leaflet.pub/3mbrvhyye4k2e)。听到关于严谨可能去向的具体想法和经验是令人耳目一新的，而不是仅仅希望"更好的模型"会神奇地解决可维护性问题。

最后，我喜欢这个领域的一个术语。虽然它只有 2 周历史——我可能可以屏住呼吸，直到有人把他们的一次性提示、基于 LLM 的代码审查 agent 称为 harness...
