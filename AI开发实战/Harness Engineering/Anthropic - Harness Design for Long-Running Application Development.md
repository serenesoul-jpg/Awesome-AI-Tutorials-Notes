---
title: "Harness design for long-running application development"
author: "Prithvi Rajasekaran (Anthropic Labs)"
date: "2026-03-24"
source: "https://www.anthropic.com/engineering/harness-design-long-running-apps"
tags: [harness-engineering, long-running-agents, anthropic, generator-evaluator, multi-agent, GAN]
---

# Harness design for long-running application development

> 原文作者：Prithvi Rajasekaran (Anthropic Labs team)
> 发布日期：2026年3月24日
> 原文链接：https://www.anthropic.com/engineering/harness-design-long-running-apps

---

## 背景

过去几个月，我一直在研究两个相互关联的问题：让 Claude 产生高质量的前端设计，以及让它在没有人类干预的情况下构建完整的应用。这项工作源于我们早期在前端设计 skill 和长运行编码 agent harness 方面的努力。

受 **Generative Adversarial Networks (GANs)** 启发，我设计了一个包含 **generator** 和 **evaluator** agent 的多 agent 结构。构建一个能够可靠评分输出（且具备品味）的评估器，意味着首先要开发一套标准，将主观判断如"这个设计好吗？"转化为具体的、可评分的术语。

然后我将这些技术应用于长运行自主编码，从我们早期的 harness 工作中借鉴了两个经验：将构建分解为可处理的小块，以及使用结构化工件在会话之间传递上下文。最终结果是一个**三 agent 架构——planner、generator 和 evaluator**——在多小时的自主编码会话中产生了丰富的全栈应用。

## 为什么朴素实现会失败

我们之前已经证明，harness 设计对长运行 agentic 编码的有效性有实质性影响。在早期实验中，我们使用 initializer agent 将产品规格分解为任务列表，coding agent 一次实现一个功能，然后将工件传递给下一个会话以跨会话携带上下文。更广泛的开发者社区也 converged on 类似的见解。

但仍有一些问题持续存在。对于更复杂的任务，agent 仍然倾向于随着时间的推移偏离轨道。在分解这个问题时，我们观察到 agent 执行此类任务时的两种常见失败模式。

### 失败模式一：上下文窗口填充导致失去连贯性

模型在冗长任务上往往会失去连贯性，因为上下文窗口被填满（参见我们关于上下文工程的文章）。一些模型还表现出**"上下文焦虑"**，即当它们接近自己认为的上下文限制时，开始过早地收尾工作。

**上下文重置**——完全清除上下文窗口并启动一个新的 agent，结合一个结构化交接来携带前一个 agent 的状态和下一步——解决了这两个问题。

这与 **compaction** 不同，在 compaction 中，对话的早期部分被就地总结，以便同一个 agent 可以在缩短的历史上继续。虽然 compaction 保持了连续性，但它没有给 agent 一个干净的 slate，这意味着上下文焦虑仍然可能持续。重置提供了一个干净的 slate，代价是交接工件必须有足够的状态让下一个 agent 干净地接手工作。

### 失败模式二：自我评估

当被要求评估它们产生的作品时，agent 倾向于自信地赞美作品——即使对人类观察者来说，质量明显平庸。这个问题在主观任务如设计中尤其突出，因为没有可验证的软件测试那样的二进制检查。

然而，即使在有可验证结果的任务上，agent 有时也会表现出阻碍其表现的差判断。**将做工作的 agent 与评判它的 agent 分开被证明是解决这个问题的强有力杠杆**。

## 前端设计：让主观质量可评分

我从前端设计开始实验，在那里自我评估问题最为明显。没有任何干预的情况下，Claude 通常倾向于安全、可预测的布局，技术上功能正常但视觉上平淡无奇。

### 两个关键洞察

1. 虽然美学不能完全被简化为一个分数——个人品味总是会有所不同——但它们可以通过编码设计原则和偏好的评分标准来改善。"这个设计美吗？"很难一致地回答，但"这个设计是否遵循我们对好设计的原则？"给了 Claude 一些具体的评分依据。
2. 通过将前端生成与前端评分分开，我们可以创建一个反馈循环，推动生成器产生更强的输出。

### 四个评分标准

- **Design quality（设计质量）**：设计是否感觉像一个连贯的整体，而不是部分的集合？强大的工作意味着颜色、排版、布局、图像和其他细节结合起来创造一种独特的氛围和身份。
- **Originality（原创性）**：是否有自定义决策的证据，还是模板布局、库默认值和 AI 生成的模式？人类设计师应该能识别出有意的创意选择。未经修改的 stock 组件——或 AI 生成的明显标志如紫色渐变覆盖白色卡片——在这里失败。
- **Craft（工艺）**：技术执行：排版层次、间距一致性、色彩和谐、对比度比率。这是能力检查而不是创意检查。大多数合理的实现默认在这里表现良好；失败意味着基础被破坏。
- **Functionality（功能性）**：独立于美学之外的可用性。用户能否理解界面做什么，找到主要操作，并在不猜测的情况下完成任务？

我强调设计质量和原创性高于工艺和功能性。Claude 默认在工艺和功能性上得分很好，因为所需的技术能力往往对模型来说很自然。但在设计和原创性上，Claude 经常产生充其量平淡无奇的输出。

### 评估器校准

我使用 few-shot 示例和详细分数分解来校准评估器。这确保了评估器的判断与我的偏好一致，并减少了跨迭代的分数漂移。

### 生成-评估循环

我在 Claude Agent SDK 上构建了这个循环。一个 generator agent 首先基于用户提示创建 HTML/CSS/JS 前端。我给评估器 Playwright MCP，让它在评分前直接与实时页面交互。在实践中，评估器会自行导航页面，截图并仔细研究实现，然后产生评估。该反馈流回 generator 作为下一次迭代的输入。

我每个生成运行 5 到 15 次迭代，每次迭代通常推动 generator 朝着更独特的方向发展，因为它回应评估器的批评。

### 一个显著的例子

我提示模型为一个荷兰艺术博物馆创建一个网站。到第九次迭代时，它产生了一个干净、深色主题的虚构博物馆落地页。页面在视觉上很精致，但大体上符合我的预期。然后，在第十个循环中，它完全废弃了这种方法，将网站重新想象为一种空间体验：一个带有棋盘地板的 3D 房间，用 CSS 透视渲染，艺术品以自由形式的位置挂在墙上，基于门口的画廊房间导航而不是滚动或点击。这是我以前从未在单次生成中见过的创意飞跃。

## 扩展到全栈编码

### 三 Agent 架构

**Planner（规划器）**：
- 接受简单的 1-4 句提示，扩展为完整的产品规格
- 被要求对范围保持雄心勃勃
- 专注于产品上下文和高层技术设计，而不是详细的技术实现
- 还被要求寻找将 AI 功能融入产品规格的机会

**Generator（生成器）**：
- 以 sprint 方式工作，从规格中一次选择一个功能
- 每个 sprint 用 React、Vite、FastAPI 和 SQLite（后来 PostgreSQL）栈实现应用
- 在每个 sprint 结束时自我评估工作，然后交接给 QA
- 有 git 进行版本控制

**Evaluator（评估器）**：
- 使用 Playwright MCP 像用户一样点击运行中的应用
- 测试 UI 功能、API 端点和数据库状态
- 根据发现的 bug 和一组标准对每个 sprint 进行评分
- 每个标准有一个硬阈值，如果任何一个低于阈值，sprint 失败

### Sprint Contract

在每个 sprint 之前，generator 和 evaluator 协商一个 sprint contract：在编写任何代码之前就同意该工作块的"完成"是什么样子。这存在是因为产品规格是有意高层的，我想要一个步骤来弥合用户故事和可测试实现之间的差距。

### 通信方式

通信通过文件处理：一个 agent 写一个文件，另一个 agent 读取它并在该文件内或用一个新文件回应，前一个 agent 会读取。这保持了工作忠于规格，而不会过早过度指定实现。

## 实验结果

### Retro Video Game Maker（复古视频游戏制作器）

提示：创建一个包含关卡编辑器、精灵编辑器、实体行为和可玩测试模式的 2D 复古游戏制作器。

| Harness | 持续时间 | 成本 |
|---------|----------|------|
| Solo（单 agent） | 20 分钟 | $9 |
| Full harness（完整 harness） | 6 小时 | $200 |

Harness 贵了 20 多倍，但输出质量的差异立即可见。

Solo 运行的核心功能（游戏运行时）根本不起作用。而 harness 运行不仅核心功能工作，还额外实现了：精灵动画系统、行为模板、音效和音乐、AI 辅助精灵生成器和关卡设计师，以及游戏导出与可分享链接。

### 评估器发现的问题示例

| Contract 标准 | 评估器发现 |
|--------------|-----------|
| Rectangle fill tool allows click-drag to fill a rectangular area with selected tile | **FAIL** — Tool only places tiles at drag start/end points instead of filling the region. `fillRectangle` function exists but isn't triggered properly on mouseUp. |
| User can select and delete placed entity spawn points | **FAIL** — Delete key handler at `LevelEditor.tsx:892` requires both `selection` and `selectedEntityId` to be set, but clicking an entity only sets `selectedEntityId`. Condition should be `selection \|\| (selectedEntityId && activeLayer === 'entity')`. |
| User can reorder animation frames via API | **FAIL** — `PUT /frames/reorder` route defined after `/{frame_id}` routes. FastAPI matches 'reorder' as a frame_id integer and returns 422: "unable to parse string as an integer." |

### Digital Audio Workstation (DAW) 实验

提示：使用 Web Audio API 在浏览器中构建一个功能齐全的 DAW。

| Agent & Phase | Duration | Cost |
|-------------|----------|------|
| Planner | 4.7 min | $0.46 |
| Build (Round 1) | 2 hr 7 min | $71.08 |
| QA (Round 1) | 8.8 min | $3.24 |
| Build (Round 2) | 1 hr 2 min | $36.89 |
| QA (Round 2) | 6.8 min | $3.09 |
| Build (Round 3) | 10.9 min | $5.88 |
| QA (Round 3) | 9.6 min | $4.06 |
| **Total V2 Harness** | **3 hr 50 min** | **$124.70** |

QA agent 仍然捕获了真正的差距：
- 音频录制仍然是 stub-only（按钮切换但没有麦克风捕获）
- Clip 通过边缘拖动调整大小和 clip 分割未实现
- 效果可视化是数字滑块，不是图形化的（没有 EQ 曲线）

## 简化 Harness

随着 Opus 4.6 的发布，模型能力大幅提升，harness 可以大幅简化：

- **移除了 sprint 结构**：Opus 4.6 原生能够处理没有这种分解的工作
- **Planner 仍然有价值**：没有 planner，generator 会低估范围
- **Evaluator 的价值取决于任务边界**：对于 generator 能可靠独立完成的部分，evaluator 是不必要的开销；对于仍在 generator 能力边缘的部分，evaluator 继续提供真正的提升

## 关键教训

1. **始终对你正在构建的模型进行实验**，在真实问题上阅读它的 trace，并调整其性能以达到你想要的结果。
2. **对于更复杂的任务，有时有空间通过分解任务并对问题的每个方面应用专门的 agent 来获得提升**。
3. **当新模型发布时，通常最好重新审视 harness**，剥离不再对性能起支撑作用的部分，并添加新的部分来实现以前不可能实现的更大能力。

> "随着模型改进，有趣的 harness 组合空间不会缩小。相反，它移动了，AI 工程师的有趣工作是不断找到下一个新颖的组合。"
