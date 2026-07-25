---
type: dashboard
area: AI-Dev
---

# AI-Dev 能力领域总览

## 1. 当前重点能力
- [ ] 深入理解 Transformer 训练目标
- [ ] 掌握 MCP / Agent 协议基础
- [ ] 熟悉 Next.js + Go 全栈部署

---

## 2. 知识地图

### K1 - 基础理论与概念
- AI 技术基础、学习范式、核心概念、计算基础

### K2 - 技术方法与实现
- 优化方法、向量技术、模型架构、训练技术

### K3 - 工具平台与生态
- AI 平台、基础设施、开发工具

### K4 - 行业趋势与前沿
- 产品分析、市场动态、技术趋势

### K5 - 学习路径与实践
- 系统路径、实战案例、[[K5-学习路径与实践/AI学习资料库|AI学习资料库]]

### K6 - 前沿观点与思考
- 专家观点、哲学思辨

---

## 3. 实战项目链接
- [[01_PROJECTS/Startup_OpenPenPal/OpenPenPal|OpenPenPal]]
- [[01_PROJECTS/Qiji_LatentSpace_S9/潜空间Season9|潜空间Season9]]

---

## 4. 自动索引区 🤖

### 📌 近期活跃笔记（自动）
> 按修改时间倒序，自动显示你最近在动的笔记

```dataview
TABLE
  dateformat(file.ctime, "yyyy-MM-dd") as "创建时间",
  dateformat(file.mtime, "yyyy-MM-dd HH:mm") as "最后修改"
FROM "02_AREAS/AI-Dev"
WHERE file.name != this.file.name
SORT file.mtime DESC
LIMIT 10
```

### 🆕 近期新增笔记（自动）
> 按创建时间倒序，捕捉本周新建的笔记

```dataview
TABLE
  dateformat(file.ctime, "yyyy-MM-dd HH:mm") as "创建时间",
  file.folder as "位置"
FROM "02_AREAS/AI-Dev"
WHERE file.name != this.file.name
SORT file.ctime DESC
LIMIT 10
```

### 🔖 待分类笔记（自动）
> 抓取没有打标签的笔记，提醒你在周回顾时整理

```dataview
LIST
FROM "02_AREAS/AI-Dev"
WHERE (length(file.tags) = 0 OR !file.tags)
  AND file.name != this.file.name
SORT file.mtime DESC
```


---

## 💡 Index 维护指南

**本 Index 采用"三层漏斗"维护策略：**

1. **第一层（全自动）**：上面的 Dataview 自动抓取所有笔记，你只管写
2. **第二层（软连接）**：在子笔记里加 `up: [[AI-Dev/Index]]`，反向链接会自动显示
3. **第三层（精选园艺）**：每周回顾时，从"待分类"里挑选 5-10% 的精华笔记，手动添加到"知识地图"区

**周回顾时的 10 分钟维护清单：**
- [ ] 查看"待分类笔记"区，给重要笔记打上标签
- [ ] 从"近期活跃"里，把值得长期参考的笔记提升到"知识地图"
- [ ] 更新"当前重点能力"的 checkbox
