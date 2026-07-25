---
title: "My AI Adoption Journey"
author: "Mitchell Hashimoto"
date: "2026-02-05"
source: "https://mitchellh.com/writing/my-ai-adoption-journey"
tags: [harness-engineering, ai-adoption, ghostty, mitchell-hashimoto, agent-workflow]
---

# My AI Adoption Journey

> 原文作者：Mitchell Hashimoto (Ghostty 创始人，HashiCorp 联合创始人)
> 发布日期：2026年2月5日
> 原文链接：https://mitchellh.com/writing/my-ai-adoption-journey

---

> "My experience adopting any meaningful tool is that I've necessarily gone through three phases: (1) a period of inefficiency (2) a period of adequacy, then finally (3) a period of workflow and life-altering discovery."

> "In most cases, I have to force myself through phase 1 and 2 because I usually have a workflow I'm already happy and comfortable with. Adopting a tool feels like work, and I *do not* want to put in the effort, but I usually do in an effort to be a well-rounded person of my craft."

> "This blog post was fully written by hand, in my own words. I hate that I have to say that but especially given the subject matter, I want to be explicit about it."

---

## Step 1: Drop the Chatbot

"Immediately cease trying to perform meaningful work via a chatbot (e.g. ChatGPT, Gemini on the web, etc.). Chatbots have real value and are a daily part of my AI workflow, but their utility in coding is highly limited because you're mostly hoping they come up with the right results based on their prior training, and correcting them involves a human (you) to tell them they're wrong repeatedly. It is inefficient."

**要找到价值，你必须使用一个 agent。** Agent 是行业采用的术语，指能够聊天并循环调用外部行为的 LLM。至少，agent 必须能够：读取文件、执行程序、发起 HTTP 请求。

> "While I was still a heavy AI skeptic, my first 'oh wow' moment was pasting a screenshot of Zed's command palette into Gemini, asking it to reproduce it with SwiftUI, and being truly flabbergasted that it did it *very well*. The command palette that ships for macOS in Ghostty today is only very lightly modified from what Gemini produced for me in seconds."

## Step 2: Reproduce Your Own Work

"The next phase on my journey I tried Claude Code. I'll cut to the chase: I initially wasn't impressed. I just wasn't getting good results out of my sessions."

"Instead of giving up, I **forced myself to reproduce all my manual commits with agentic ones.** I literally did the work twice. I'd do the work manually, and then I'd fight an agent to produce identical results in terms of quality and function."

"This was *excruciating*, because it got in the way of simply getting things done. But I've been around the block with non-AI tools enough to know that friction is natural, and I can't come to a firm, defensible conclusion without exhausting my efforts."

### 发现的三条原则

1. **"Break down sessions into separate clear, actionable tasks. Don't try to 'draw the owl' in one mega session."**
2. **"For vague requests, split the work into separate planning vs. execution sessions."**
3. **"If you give an agent a way to verify its work, it more often than not fixes its own mistakes and prevents regressions."**

> "All of this led to significant efficiency gains, to the point where I was starting to naturally use agents in a way that I felt was no slower than doing it myself (but I still didn't feel it was any faster, since I was mostly babysitting an agent)."

> "The negative space here is worth reiterating: part of the efficiency gains here were understanding when *not* to reach for an agent."

## Step 3: End-of-Day Agents

"To try to find some efficiency, I next started up a new pattern: **block out the last 30 minutes of every day to kick off one or more agents.**"

假设：如果 agent 能在我无法工作的时间取得一些*积极进展*，也许我能获得一些效率。

发现的有用工作类别：
- **深度研究会话**：让 agent 调查某个领域，例如找到特定语言中特定许可证类型的所有库，并为每个库生成多页摘要
- **并行 agent 尝试不同的模糊想法**：不期望它们产生可发布的东西，但可能揭示第二天任务时的未知未知
- **Issue 和 PR 分类/审查**：Agent 擅长使用 `gh` (GitHub CLI)，手动脚本快速启动多个并行 agent 来分类 issue

> "I was happy, and I was starting to feel like I was doing more than I was doing prior to AI, if only slightly."

## Step 4: Outsource the Slam Dunks

"By this point, I was getting very confident about what tasks my AI was and wasn't great at. I had really high confidence with certain tasks that the AI would achieve a mostly-correct solution. So the next step on my journey was: **let agents do all of that work while I worked on other tasks.**"

"More specifically, I would start each day by taking the results of my prior night's triage agents, filter them manually to find the issues that an agent will almost certainly solve well, and then keep them going in the background (one at a time, not in parallel)."

"Meanwhile, **I'd work on something else.** I wasn't going to social media, I wasn't watching videos, etc. I was in my own, normal, pre-AI deep thinking mode working on something I wanted to work on or had to work on."

> **Very important at this stage: turn off agent desktop notifications.** Context switching is very expensive. In order to remain efficient, I found that it was my job as a human to be in control of when I interrupt the agent, not the other way around.

> "At this point I was firmly in the 'no way I can go back' territory. I felt more efficient, but even if I wasn't, the thing I liked the most was that I could now focus my coding and thinking on tasks I really loved while still adequately completing the tasks I didn't."

## Step 5: Engineer the Harness

> "At risk of stating the obvious: agents are much more efficient when they produce the right result the first time, or at worst produce a result that requires minimal touch-ups. The most sure-fire way to achieve this is to give the agent fast, high quality tools to automatically tell it when it is wrong."

> "I don't know if there is a broad industry-accepted term for this yet, but I've grown to calling this **'harness engineering.'** It is the idea that anytime you find an agent makes a mistake, you take the time to engineer a solution such that the agent never makes that mistake again."

两种形式：

### 1. 更好的隐式提示 (AGENTS.md)

对于简单的事情，如 agent 反复运行错误的命令或找到错误的 API，更新 `AGENTS.md`（或等效文件）。

[来自 Ghostty 的 AGENTS.md 示例](https://github.com/ghostty-org/ghostty/blob/ca07f8c3f775fe437d46722db80a755c2b6e6399/src/inspector/AGENTS.md)：每一行都基于一个不良的 agent 行为，它几乎完全解决了所有这些问题。

### 2. 实际的编程工具

例如，截图脚本、运行过滤测试等。这通常与 AGENTS.md 更改配对，让它知道这个工具的存在。

> **"This is where I'm at today."** I'm making an earnest effort whenever I see an agent do a Bad Thing to prevent it from ever doing that bad thing again.

## Step 6: Always Have an Agent Running

"Simultaneous to step 5, I'm also operating under the goal of **having an agent running at all times.** If an agent isn't running, I ask myself 'is there something an agent could be doing for me right now?'"

> "I'm not [yet?] running multiple agents, and currently don't really want to. I find having the one agent running is a good balance for me right now between being able to do deep, manual work I find enjoyable, and babysitting my kind of stupid and yet mysteriously productive robot friend."

> "The 'have an agent running at all times' goal is still just a goal. I'd say right now I'm maybe effective at having a background agent running 10 to 20% of a normal working day. But, I'm actively working to improve that."

> **"I don't want to run agents for the sake of running agents."** I only want to run them when there is a task I think would be truly helpful to me. Part of the challenge of this goal is improving my own workflows and tools so that I can have a constant stream of high quality work to do that I can delegate.

## Today

"And that's where I'm at today."

"Through this journey, I've personally reached a point where I'm having success with modern AI tooling and I believe I'm approaching it with the proper measured view that is grounded in reality. I really don't care one way or the other if AI is here to stay, I'm a software craftsman that just wants to build stuff for the love of the game."

"The whole landscape is moving so rapidly that I'm sure I'll look back at this post very quickly and laugh at my naivete. But, as they say, if you can't be embarassed about your past self, you're probably not growing. I just hope I'll grow in the right direction!"

---

## 脚注

1. "Modern coding models like Opus and Codex are specifically trained to bias towards using tools compared to conversational models."
2. "Due to the rapid pace of innovation in models, I have to constantly revisit my priors on this one."
3. "The skill formation issues particularly in juniors without a strong grasp of fundamentals deeply worries me, however."
4. "I don't work for, invest in, or advise any AI companies."
