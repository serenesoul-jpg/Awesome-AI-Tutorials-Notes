---
type: dashboard
area: AI-Dev
---

# AI 开发实战 - 能力领域总览

## 1. 当前重点能力
- [ ] 深入理解 Transformer 训练目标
- [ ] 掌握 MCP / Agent 协议基础
- [ ] 熟悉 Next.js + Go 全栈部署

---

## 2. 知识地图

### K1 - 基础理论与概念
- 核心概念、计算基础、学习范式、AI技术基础、LLM-Fundamentals

### K2 - 技术方法与实现
- 编译优化、分布式技术、模型架构、向量技术、训练技术、应用技术、优化方法、语言智能体

### K3 - 工具平台与生态
- 编译器与Runtime、基础设施、技术调研、开发工具、开发平台、深度学习框架、AI平台、Claude-Code

### K4 - 行业趋势与前沿
- 产品分析、市场动态、技术趋势

### K5 - 学习路径与实践
- 端侧AI芯片、课程设计、实战案例、系统路径

### K6 - 前沿观点与思考
- 专家观点、哲学思辨

---

## 3. 交叉参考

- 面试题库中对应的知识点：[[AI大模型面试题/README|AI大模型面试题库]]

---

## 4. 自动索引区

### 近期活跃笔记

``dataview
TABLE
  dateformat(file.ctime, "yyyy-MM-dd") as "创建时间",
  dateformat(file.mtime, "yyyy-MM-dd HH:mm") as "最后修改"
FROM "AI开发实战"
WHERE file.name != this.file.name
SORT file.mtime DESC
LIMIT 10
``

### 近期新增笔记

``dataview
TABLE
  dateformat(file.ctime, "yyyy-MM-dd HH:mm") as "创建时间",
  file.folder as "位置"
FROM "AI开发实战"
WHERE file.name != this.file.name
SORT file.ctime DESC
LIMIT 10
``

### 待分类笔记

``dataview
LIST
FROM "AI开发实战"
WHERE (length(file.tags) = 0 OR !file.tags)
  AND file.name != this.file.name
SORT file.mtime DESC
``

---

## 维护指南

1. **全自动**：Dataview 自动抓取所有笔记，你只管写
2. **软连接**：在子笔记里加 `up: [[Index]]`，反向链接会自动显示
3. **精选园艺**：每周回顾时，从"待分类"里挑选精华笔记，手动添加到"知识地图"区