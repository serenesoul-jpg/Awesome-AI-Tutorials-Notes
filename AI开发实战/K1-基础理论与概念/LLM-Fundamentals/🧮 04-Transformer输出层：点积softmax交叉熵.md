---
title: 🧮 04-Transformer输出层：点积softmax交叉熵
date: '2025-11-24'
updated: '2025-11-24'
category: K1-基础理论与概念
tags:
- AI
- Deep-Learning
- Embedding
- NLP
- Transformer
- 入门
- 向量化
- 教程
status: published
description: '> **核心结论**：Transformer输出层用"语境向量与词向量的点积"作为匹配分数，softmax转成概率，交叉熵监督学习。从几何视角看，就是在语义空间中选最匹配的词。'
---

# 🧮 04-Transformer输出层：点积softmax交叉熵

> **核心结论**：Transformer输出层用"语境向量与词向量的点积"作为匹配分数，softmax转成概率，交叉熵监督学习。从几何视角看，就是在语义空间中选最匹配的词。

## 1️⃣ 语言建模目标

### 任务定义

给定前面的token序列，**预测下一个token的概率分布**。

$$P(x_t | x_1, x_2, \ldots, x_{t-1})$$

### 训练目标

**最大化正确词的概率**：

$$\max \sum_{t} \log P(x_t | x_1, \ldots, x_{t-1})$$

等价于**最小化交叉熵损失**。

### 直觉理解

```
输入：  "今天天气真"
目标：  预测下一个词是 "好" 的概率最大

模型需要学会：
1. 理解"今天天气真"的语境
2. 在词表中选出最合适的下一个词
```

---

## 2️⃣ 语境向量与词向量

### Transformer的处理过程

```
输入tokens: [今天, 天气, 真]
     │
     ▼
┌─────────────────┐
│  Token Embedding │
└─────────────────┘
     │
     ▼
┌─────────────────┐
│  Positional Enc  │
└─────────────────┘
     │
     ▼
┌─────────────────┐
│  Transformer    │
│  Blocks × N     │
│  (Self-Attention│
│   + FFN)        │
└─────────────────┘
     │
     ▼
   h_t (语境向量)
```

### 语境向量 $h_t$

- 经过多层self-attention后得到
- 代表**"当前位置的语境信息"**
- 包含了前文所有相关信息的融合
- 维度通常与embedding维度相同（如768维）

### 词向量 $e_w$

- 每个词在词表中有一个embedding
- 代表**该词的语义表示**
- 在输出层，通常复用输入的embedding矩阵

---

## 3️⃣ 点积分数（Logits）

### 计算方式

对词表中的每个词 $w$：

$$\text{logit}_w = h_t^T \cdot e_w$$

即语境向量与词向量的**点积**。

### 几何含义

| 情况 | 点积值 | 含义 |
|------|--------|------|
| $h_t$ 和 $e_w$ 方向接近 | 大 | 该词在此语境下很合适 |
| $h_t$ 和 $e_w$ 正交 | 接近0 | 该词与语境无关 |
| $h_t$ 和 $e_w$ 方向相反 | 负 | 该词不适合此语境 |

### 归一化的情况

如果 $h_t$ 和 $e_w$ 都做了归一化：

$$h_t^T \cdot e_w = \cos \theta$$

点积就**等于余弦相似度**！

### 代码表示

```python
# h_t: 语境向量 [batch_size, hidden_dim]
# E: 词embedding矩阵 [vocab_size, hidden_dim]

logits = torch.matmul(h_t, E.T)  # [batch_size, vocab_size]
```

---

## 4️⃣ Softmax概率

### 从Logits到概率

$$P_{\text{model}}(w) = \frac{\exp(\text{logit}_w)}{\sum_{v \in V} \exp(\text{logit}_v)}$$

### 作用

1. **把所有候选词的分数变成概率分布**
2. 分数越大，概率越高
3. 所有概率之和 = 1

### 温度参数

实际使用中常加入温度 $T$：

$$P(w) = \frac{\exp(\text{logit}_w / T)}{\sum_{v} \exp(\text{logit}_v / T)}$$

| 温度 | 效果 |
|------|------|
| $T < 1$ | 更确定（高概率更高）|
| $T = 1$ | 标准softmax |
| $T > 1$ | 更平滑（分布更均匀）|

### 代码表示

```python
import torch.nn.functional as F

probs = F.softmax(logits / temperature, dim=-1)
```

---

## 5️⃣ 交叉熵损失

### 真实分布

$$P_{\text{true}}(w) = \begin{cases} 1 & \text{if } w = \text{正确词} \\ 0 & \text{otherwise} \end{cases}$$

这是一个one-hot分布。

### 交叉熵定义

$$\text{Loss} = -\sum_{w \in V} P_{\text{true}}(w) \cdot \log P_{\text{model}}(w)$$

### 简化形式

由于真实分布是one-hot：

$$\text{Loss} = -\log P_{\text{model}}(\text{正确词})$$

### 直觉理解

- 模型给**正确词概率越高**，损失越小
- 训练过程就是不断调整参数，使正确词的概率上升

### 代码表示

```python
import torch.nn.functional as F

# logits: [batch_size, vocab_size]
# targets: [batch_size] (正确词的索引)

loss = F.cross_entropy(logits, targets)
```

---

## 6️⃣ 从几何直觉看整套机制

### 整体流程图

```
前文tokens
    │
    ▼
┌──────────────┐
│ Transformer  │
│   编码器     │
└──────────────┘
    │
    ▼
h_t (语境向量)
    │
    ▼
┌──────────────────────────────────────┐
│  与词表中每个词向量做点积              │
│  logit_w = h_t · e_w                 │
│                                      │
│  "好": 0.85  "差": 0.12  "的": 0.03 │
└──────────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────────┐
│  Softmax转为概率                      │
│                                      │
│  P("好")=0.72  P("差")=0.15  ...    │
└──────────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────────┐
│  交叉熵损失                           │
│                                      │
│  Loss = -log P(正确词)               │
└──────────────────────────────────────┘
    │
    ▼
反向传播，更新参数
```

### 语义视角的理解

训练过程**同时**在做两件事：

#### 1. 学习生成语境向量

模型学会：
- 如何从上下文提取关键信息
- 如何融合不同位置的语义
- 如何形成对"下一个词应该是什么"的预期

#### 2. 学习词向量空间的排布

词embedding学会：
- 语义相似的词在空间中靠近
- 在特定语境下合适的词，与语境向量方向接近
- 形成合理的语义空间结构

### 核心洞察

> **训练语言模型的过程**
>
> = 一方面学习如何编码语境
>
> = 一方面学习词向量空间的几何结构
>
> = 使得"**语义合适的词**"在语境向量周围得分更高

---

## 7️⃣ 与检索的统一视角

### 语言模型输出层

```python
# 从词表中"检索"最合适的下一个词
logits = query_vector @ embedding_matrix.T  # query = h_t
probs = softmax(logits)
```

### 语义检索系统

```python
# 从文档库中"检索"最相关的文档
scores = query_embedding @ document_embeddings.T
top_k = argsort(scores)[-k:]
```

### 统一视角

| 系统 | Query | Keys | 度量 |
|------|-------|------|------|
| 语言模型输出层 | 语境向量 $h_t$ | 词向量 $e_w$ | 点积 |
| 语义检索 | 查询embedding | 文档embedding | 余弦/点积 |
| Attention | Q向量 | K向量 | 缩放点积 |

**本质都是**：在向量空间中找最匹配的对象。

---

## 8️⃣ 实际代码示例

### 简化的输出层实现

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class LMHead(nn.Module):
    """语言模型输出层"""

    def __init__(self, hidden_dim, vocab_size):
        super().__init__()
        # 词embedding矩阵（通常与输入embedding共享）
        self.embedding = nn.Embedding(vocab_size, hidden_dim)

    def forward(self, hidden_states, targets=None):
        """
        hidden_states: [batch, seq_len, hidden_dim] - 语境向量
        targets: [batch, seq_len] - 正确词的索引
        """
        # 计算logits（点积）
        logits = torch.matmul(
            hidden_states,
            self.embedding.weight.T
        )  # [batch, seq_len, vocab_size]

        if targets is not None:
            # 计算交叉熵损失
            loss = F.cross_entropy(
                logits.view(-1, logits.size(-1)),
                targets.view(-1)
            )
            return logits, loss

        return logits

    def generate(self, hidden_state, temperature=1.0):
        """生成下一个token"""
        logits = torch.matmul(hidden_state, self.embedding.weight.T)
        probs = F.softmax(logits / temperature, dim=-1)
        next_token = torch.multinomial(probs, num_samples=1)
        return next_token
```

### 使用示例

```python
# 初始化
lm_head = LMHead(hidden_dim=768, vocab_size=50000)

# 训练时
hidden_states = transformer(input_ids)  # [batch, seq, 768]
logits, loss = lm_head(hidden_states, targets=target_ids)
loss.backward()

# 生成时
next_token = lm_head.generate(hidden_states[:, -1, :])
```

---

## 🔗 关联笔记

- **上一篇**：[[📊 03-共现统计与分布式语义]]
- **索引**：[[🗺️ 00-LLM基础索引：向量与语义空间]]
- **实践**：[[🔧 工具实践/Embedding与余弦相似度：原理实践与最佳实践]]

---

## 💡 一句话记忆

> **点积选词 + Softmax归一 + 交叉熵监督**
>
> 训练过程既学编码语境，也学词向量空间，使合适的词在语境附近得分高。

---
**📅 更新日期**: 2025-01-21
**🏷️ 标签**: #Transformer #输出层 #Softmax #交叉熵 #LLM基础