---
title: Harness Design for Long-Running Application Development
author: Prithvi Rajasekaran (Anthropic Labs)
source: https://www.anthropic.com/engineering/harness-design-long-running-apps
date: 2026-03-24
tags: [harness-design, long-running, multi-agent, generator-evaluator, GAN, anthropic]
---

> 原文链接: https://www.anthropic.com/engineering/harness-design-long-running-apps
> 作者: Prithvi Rajasekaran (Anthropic Labs 团队成员)
> 发布日期: 2026-03-24

---

## 背景

过去几个月，作者一直在研究两个相互关联的问题：
1. 让 Claude 产出高质量的前端设计
2. 让 Claude 无需人工干预就能构建完整应用

这项工作源于早期的前端设计 skill 和长运行编码 agent harness 的努力。虽然通过 prompt engineering 和 harness design 将 Claude 的表现提升到了基线以上，但两者最终都遇到了天花板。

## 突破：GAN 启发的多 Agent 架构

受 **Generative Adversarial Networks (GANs)** 启发，设计了一个包含 **generator（生成器）** 和 **evaluator（评估器）** agent 的多 agent 结构。

构建一个可靠且有品味地评分输出的评估器，意味着首先开发一套标准，将主观判断（如"这个设计好吗？"）转化为具体的、可评分的术语。

## 为什么朴素实现会失败

### 失败模式 1：上下文衰减

模型在上下文窗口填满时倾向于失去连贯性。一些模型还表现出 **"上下文焦虑"**——当接近它们认为的上下文限制时，开始过早地结束工作。

**Context resets（上下文重置）** 解决了这个问题：完全清除上下文窗口，让新的 agent 开始，结合结构化的交接来携带前一个 agent 的状态和下一步。这与 compaction（压缩）不同——compaction 保留了连续性但没有给 agent 一个干净的 slate。

在测试中，Claude Sonnet 4.5 表现出足够强烈的上下文焦虑，仅靠 compaction 不足以支持强大的长任务表现，因此上下文重置成为 harness 设计的核心。

### 失败模式 2：自我评估偏差

当被要求评估自己产出的工作时，agent 倾向于自信地赞扬工作——即使对人类观察者来说质量明显平庸。这在主观任务（如设计）中尤其明显。

**将做工作的 agent 和评判它的 agent 分离**，被证明是解决这个问题的强有力杠杆。

## 前端设计实验：让主观质量可评分

### 四个评分标准

1. **Design quality（设计质量）** - 设计是否感觉像一个连贯的整体而非部分的集合？颜色、排版、布局、图像等细节是否结合创造了独特的氛围和身份？
2. **Originality（原创性）** - 是否有自定义决策的证据，还是模板布局、库默认值和 AI 生成模式？人类设计师应该能识别出有意的创意选择。
3. **Craft（工艺）** - 技术执行：排版层次、间距一致性、色彩和谐、对比度比率。这是能力检查而非创造力检查。
4. **Functionality（功能性）** - 独立于美学的可用性。用户能否理解界面的功能、找到主要操作、无需猜测即可完成任务？

重点强调 **design quality** 和 **originality** 超过 craft 和 functionality。Claude 默认在 craft 和 functionality 上得分很好，但在 design 和 originality 上经常产出平淡的输出。

### 评估器校准

使用 few-shot 示例和详细分数分解来校准评估器，确保评估器的判断与作者偏好一致，减少迭代间的分数漂移。

### 迭代结果

- 每次生成运行 5-15 次迭代
- 每次迭代通常推动生成器向更独特的方向发展
- 评估器通过 Playwright MCP 主动导航页面而非评分静态截图
- 完整运行可长达 **4 小时**
- 生成器在每次评估后做出战略决策：如果分数趋势良好则精炼当前方向，如果方法不起作用则转向完全不同的美学

### 一个显著的例子

提示模型为荷兰艺术博物馆创建网站。到第九次迭代时，它产出了一个干净、深色主题的虚构博物馆着陆页。然后在第十次循环中，它完全废弃了这种方法，将其重新想象为**空间体验**：一个带有棋盘地板的 3D 房间，用 CSS perspective 渲染，艺术品以自由形式位置挂在墙上，基于门口的导航而非滚动或点击。这是单次生成中从未见过的创意飞跃。

## 扩展到全栈开发

### 三 Agent 架构

**Planner（规划器）**：
- 将简单的 1-4 句 prompt 扩展为完整的产品 spec
- 被提示在范围上要雄心勃勃
- 专注于产品上下文和高级技术设计，而非详细技术实现
- 担心如果规划器试图预先指定细粒度技术细节并出错，spec 中的错误会级联到下游实现
- 还被要求寻找将 AI 功能融入产品 spec 的机会

**Generator（生成器）**：
- 以 sprint 方式工作，从 spec 中一次挑选一个功能
- 每个 sprint 用 React、Vite、FastAPI 和 SQLite（后来 PostgreSQL）栈实现应用
- 在每个 sprint 结束时自我评估工作，然后交接给 QA
- 使用 git 进行版本控制

**Evaluator（评估器）**：
- 使用 Playwright MCP 像用户一样点击运行中的应用
- 测试 UI 功能、API 端点和数据库状态
- 根据发现的 bug 和一套标准对每个 sprint 评分
- 每个标准有硬阈值，如果任何一个低于阈值，sprint 失败，生成器获得详细的错误反馈

### Sprint Contract（冲刺合同）

在每个 sprint 之前，生成器和评估器协商 sprint contract：在任何代码编写之前，就"完成"的样子达成一致。这是因为产品 spec 是有意高层次的，需要一个步骤来弥合用户故事和可测试实现之间的差距。

通信通过文件处理：一个 agent 写入文件，另一个 agent 读取它并在该文件中回应或用新文件回应。

## 对比实验：Solo vs Full Harness

**Prompt**: 创建一个具有关卡编辑器、精灵编辑器、实体行为和可玩测试模式的 2D 复古游戏制作器。

| Harness | 持续时间 | 成本 |
|---------|---------|------|
| Solo | 20 分钟 | $9 |
| Full harness | 6 小时 | $200 |

### Solo 运行的问题

- 布局浪费空间，固定高度面板留下大部分视口为空
- 工作流僵化
- 尝试填充关卡时提示先创建精灵和实体，但 UI 没有引导用户朝那个顺序
- **实际游戏坏了** - 实体出现在屏幕上但对输入没有响应
- 实体定义和游戏运行时之间的连接断了

### Full Harness 运行的优势

- 规划器将一句话 prompt 扩展为包含 16 个功能的 spec，跨越 10 个 sprint
- 除了核心编辑器和游戏模式外，还包括精灵动画系统、行为模板、音效和音乐、AI 辅助精灵生成器和关卡设计师、游戏导出和可分享链接
- 应用立即显示出比 solo 运行更多的精致和流畅
- 画布使用完整视口，面板大小合理，界面有一致的视觉识别
- **游戏模式实际可用** - 能够移动实体并玩游戏
- 内置 Claude 集成，让用户通过 prompting 生成游戏的不同部分

### 评估器发现的问题示例

| Contract 标准 | 评估器发现 |
|--------------|-----------|
| Rectangle fill tool allows click-drag to fill a rectangular area with selected tile | **FAIL** - 工具只在拖拽起点/终点放置 tile，而不是填充区域。`fillRectangle` 函数存在但没有在 mouseUp 时正确触发。 |
| User can select and delete placed entity spawn points | **FAIL** - Delete key handler 在 `LevelEditor.tsx:892` 要求 `selection` 和 `selectedEntityId` 都设置，但点击实体只设置了 `selectedEntityId`。条件应该是 `selection \|\| (selectedEntityId && activeLayer === 'entity')`。 |
| User can reorder animation frames via API | **FAIL** - `PUT /frames/reorder` 路由定义在 `/{frame_id}` 路由之后。FastAPI 将 'reorder' 匹配为 frame_id 整数并返回 422。 |

### 调优评估器

让评估器达到这个水平需要工作。在早期运行中，评估器识别了合法问题，然后说服自己认为它们不是大问题并批准了工作。它还倾向于表面测试而非探测边缘情况。

调优循环：读取评估器的日志，找到判断与作者偏好分歧的例子，更新 QA 的 prompt 来解决这些问题。经过几轮这样的开发循环后，评估器才以作者认为合理的方式评分。

## 迭代简化 Harness

第一个 harness 结果令人鼓舞，但也笨重、缓慢且昂贵。下一步是找到在不降低性能的情况下简化 harness 的方法。

### 移除 Sprint 结构

从移除 sprint 结构开始。给定 Opus 4.6 的改进，有理由相信模型可以在没有这种分解的情况下原生处理工作。

- 保留 planner 和 evaluator，因为每个都继续增加明显的价值
- 没有 planner，生成器会低估范围：给定原始 prompt，它会直接开始构建而不先规划工作
- 将 evaluator 移到运行结束时的单次通过，而不是每个 sprint 评分

### Opus 4.6 的影响

Opus 4.6 的发布提供了进一步减少 harness 复杂性的动机。从发布博客：

> "[Opus 4.6] 计划更仔细，维持 agentic 任务更长时间，可以在更大的代码库中更可靠地操作，有更好的代码审查和调试技能来捕捉自己的错误。"

### DAW 实验结果

**Prompt**: 使用 Web Audio API 在浏览器中构建一个功能齐全的 DAW（数字音频工作站）。

| Agent & Phase | 持续时间 | 成本 |
|-------------|---------|------|
| Planner | 4.7 分钟 | $0.46 |
| Build (Round 1) | 2 小时 7 分钟 | $71.08 |
| QA (Round 1) | 8.8 分钟 | $3.24 |
| Build (Round 2) | 1 小时 2 分钟 | $36.89 |
| QA (Round 2) | 6.8 分钟 | $3.09 |
| Build (Round 3) | 10.9 分钟 | $5.88 |
| QA (Round 3) | 9.6 分钟 | $4.06 |
| **Total V2 Harness** | **3 小时 50 分钟** | **$124.70** |

### QA 仍然发现的真实问题

**第一轮反馈**：

> "这是一个设计保真度优秀、AI agent 扎实、后端稳固的强应用。主要失败点是功能完整性——虽然应用看起来令人印象深刻且 AI 集成工作良好，但几个核心 DAW 功能只是展示性的而没有交互深度：clip 无法在时间线上拖拽/移动，没有乐器 UI 面板（合成器旋钮、鼓垫），没有视觉效果编辑器（EQ 曲线、压缩器仪表）。这些不是边缘情况——它们是使 DAW 可用的核心交互，且 spec 明确要求它们。"

**第二轮反馈**：

> "剩余差距：
> - 音频录制仍然是 stub-only（按钮切换但没有麦克风捕获）
> - Clip 边缘拖拽调整大小和 clip 分割未实现
> - 效果可视化是数字滑块，不是图形化的（没有 EQ 曲线）"

## 关键教训

1. **始终对你正在构建的模型进行实验**，读取它在现实问题上的 trace，并调优其性能以实现期望的结果
2. **对于更复杂的任务**，有时通过分解任务并将专门的 agent 应用于问题的每个方面来获得提升空间
3. **当新模型发布时**，通常最好重新检查 harness，剥离不再对性能起支撑作用的部分，添加新的部分以实现以前可能不可能实现的更大能力
4. **评估器的价值取决于任务相对于当前模型可靠独立完成能力的边界位置**
5. **有趣的 harness 组合空间不会随着模型改进而缩小，而是移动**

## 致谢

感谢 Mike Krieger, Michael Agaby, Justin Young, Jeremy Hadfield, David Hershey, Julius Tarng, Xiaoyi Zhang, Barry Zhang, Orowa Sidker, Michael Tingley, Ibrahim Madha, Martina Long, Canyon Robbins 对这项工作的贡献。
