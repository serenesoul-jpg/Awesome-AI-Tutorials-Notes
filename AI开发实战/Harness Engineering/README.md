# Harness Engineering 知识库

> **Agent = Model + Harness**  
> 模型提供智能，Harness 让智能变得有用。

---

## 📚 文章列表

### OpenAI
- [Harness Engineering: Leveraging Codex in an Agent-First World](./OpenAI%20-%20Harness%20Engineering%20Leveraging%20Codex%20in%20an%20Agent-First%20World.md)  
  **作者**: Ryan Lopopolo (OpenAI Harness team)  
  **日期**: 2026-02-11  
  **核心**: 5个月零手动代码构建百万行产品，agent-first 工作流的实践指南

### Anthropic
- [Harness Design for Long-Running Application Development](./Anthropic%20-%20Harness%20Design%20for%20Long-Running%20Application%20Development.md)  
  **作者**: Prithvi Rajasekaran (Anthropic Labs)  
  **日期**: 2026-03-24  
  **核心**: Generator-Evaluator 架构，GAN 启发的多 agent 系统

- [Effective Harnesses for Long-Running Agents](./Anthropic%20-%20Effective%20Harnesses%20for%20Long-Running%20Agents.md)  
  **作者**: Justin Young (Anthropic)  
  **日期**: 2025-11-26  
  **核心**: Initializer + Coding agent 双重架构，上下文重置策略

### LangChain
- [The Anatomy of an Agent Harness](./LangChain%20-%20The%20Anatomy%20of%20an%20Agent%20Harness.md)  
  **作者**: Vivek Trivedy (LangChain)  
  **日期**: 2026-03-10  
  **核心**: Harness 解剖学，文件系统、沙盒、记忆、上下文腐烂

### Martin Fowler (Thoughtworks)
- [Harness Engineering for Coding Agent Users](./Martin%20Fowler%20-%20Harness%20Engineering%20for%20Coding%20Agent%20Users.md)  
  **作者**: Birgitta Böckeler  
  **日期**: 2026-04-02  
  **核心**: Guides & Sensors 框架，Feedforward & Feedback，Computational vs Inferential

- [Harness Engineering - First Thoughts (Memo)](./Martin%20Fowler%20-%20Harness%20Engineering%20First%20Thoughts%20(Memo).md)  
  **作者**: Birgitta Böckeler  
  **日期**: 2026-02-17  
  **核心**: 早期思考，服务模板演化，架构约束的必要性

### Mitchell Hashimoto
- [My AI Adoption Journey](./Mitchell%20Hashimoto%20-%20My%20AI%20Adoption%20Journey.md)  
  **作者**: Mitchell Hashimoto (Ghostty 创始人)  
  **日期**: 2026-02-05  
  **核心**: 个人实践的 6 个阶段，从 chatbot 到 harness engineering

---

## 🎯 核心概念

### Agent = Model + Harness
```
Model (模型)         → 提供智能
Harness (约束系统)   → 让智能变得有用
```

### Harness 的组成部分
- **System Prompts** - 系统提示
- **Tools & Skills** - 工具和技能
- **Infrastructure** - 基础设施（文件系统、沙盒、浏览器）
- **Orchestration** - 编排逻辑（子 agent、交接、模型路由）
- **Hooks & Middleware** - 钩子和中间件

### 两个维度的控制

| 维度 | Guides (前馈) | Sensors (反馈) |
|------|--------------|---------------|
| **Computational** | AGENTS.md, 配置文件 | Linters, 测试, 类型检查 |
| **Inferential** | Skills, 设计原则 | AI 代码审查, LLM as Judge |

---

## 🔑 关键模式

### 1. **Repo Knowledge as System of Record** (OpenAI)
```
docs/
├── design-docs/
├── exec-plans/
│   ├── active/
│   └── completed/
├── product-specs/
├── references/
└── quality-scores/
```

### 2. **Generator-Evaluator Loop** (Anthropic)
```
Planner → Generator → Evaluator → 反馈循环
                 ↑__________________|
```

### 3. **Initializer + Coding Agent** (Anthropic)
```
Initializer: 环境设置 + 任务分解
Coding Agent: 增量实现 + 上下文重置
```

### 4. **Context Reset Strategy**
- **Compaction**: 总结历史，同一 agent 继续
- **Reset**: 清空上下文，新 agent 接手（解决"上下文焦虑"）

---

## 💡 实践原则

### Mitchell Hashimoto 的 6 个阶段
1. **Drop the Chatbot** - 停止使用 chatbot，转向 agent
2. **Reproduce Your Own Work** - 强迫自己用 agent 复现手动工作
3. **End-of-Day Agents** - 每天最后 30 分钟启动 agent
4. **Outsource the Slam Dunks** - 让 agent 做确定能做好的事
5. **Engineer the Harness** - 构建 harness 防止重复错误
6. **Always Have an Agent Running** - 始终保持一个 agent 运行

### Birgitta Böckeler 的 Steering Loop
```
Agent 犯错 → 识别缺失能力 → 改进 Harness → 防止未来犯错
```

---

## 📊 典型失败模式与解决方案

| 失败模式 | Harness 解决方案 |
|---------|-----------------|
| 上下文窗口填满导致失去连贯性 | 上下文重置 + 结构化交接 |
| 过早宣布胜利 | 功能列表文件 + 自我验证 |
| 自我评估过于乐观 | 分离 Generator 和 Evaluator |
| 重复同样的错误 | AGENTS.md + 自定义 linter |
| 架构漂移 | 结构测试 + 定期垃圾收集 agent |

---

## 🏗️ Harness 的三个调节类别

### 1. Maintainability Harness（可维护性）
- 重复代码、圈复杂度、测试覆盖率
- 架构漂移、风格违规
- **工具**: Linters, 静态分析, 测试框架

### 2. Architecture Fitness Harness（架构适配）
- 性能要求、可观测性标准
- 模块边界、依赖方向
- **工具**: Fitness Functions, 结构测试, ArchUnit

### 3. Behaviour Harness（行为）
- 功能规格验证
- AI 生成测试质量
- **挑战**: 目前最难的部分

---

## 🎓 推荐阅读顺序

### 入门路径
1. Mitchell Hashimoto - My AI Adoption Journey（实践入门）
2. LangChain - The Anatomy of an Agent Harness（基础概念）
3. Martin Fowler - Harness Engineering for Coding Agent Users（理论框架）

### 进阶路径
4. Anthropic - Effective Harnesses for Long-Running Agents（双 agent 架构）
5. Anthropic - Harness Design for Long-Running Application Development（Generator-Evaluator）
6. OpenAI - Harness Engineering: Leveraging Codex（完整案例）

---

## 🔗 相关资源

- [Claude Code](https://github.com/anthropics/claude-code) - Anthropic 官方编码 agent
- [Ghostty](https://github.com/ghostty-org/ghostty) - Mitchell Hashimoto 的终端项目
- [ArchUnit](https://www.archunit.org/) - Java 架构测试框架
- [OpenRewrite](https://docs.openrewrite.org/) - 代码重构工具

---

## 📝 快速参考

### 何时使用 Agent vs Chatbot？
- ❌ Chatbot: 编码工作，需要反复纠错
- ✅ Agent: 能读文件、执行程序、发起 HTTP 请求

### 何时需要 Harness？
- Agent 反复犯同样的错误
- 需要减少人类审查负担
- 要在复杂任务上保持一致性
- 追求长时程自主执行

### Harness 的价值在哪里？
> "The model contains the intelligence and the harness is the system that makes that intelligence useful."  
> 模型包含智能，harness 是让智能变得有用的系统。

---

**最后更新**: 2026-06-08  
**文章数量**: 6 篇  
**总字数**: 约 50,000 字
