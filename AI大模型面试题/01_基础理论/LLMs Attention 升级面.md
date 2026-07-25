# LLMs Attention 升级面（从 Multi-Head 到 MQA / GQA / FlashAttention）

> 核心一句话：**Attention 的升级，本质上是在「表达能力」和「推理成本」之间找更优的折中——用更少的 KV 缓存、更聪明的计算方式，让长上下文和高吞吐变得可负担。**
> 这篇要搞懂三件事：①传统 Attention 在现代大模型里暴露了什么硬伤 ②主流升级路线（MQA / GQA / FlashAttention）分别改了哪里 ③各家模型为什么选这条路线而不是那条。

## 承上启下：这一篇拆的是 Transformer 骨架图里的①号零件的"升级版"

> [!tip]+ 还记得 Transformer 一层里的四个零件吗？
> ```
>   ① 注意力          ← 第 1 篇讲透了基础版；本篇讲它怎么被升级
>   ② 残差 + LayerNorm ← 第 2 篇讲透了
>   ③ FFN + 激活函数   ← 第 3 篇（上一篇）讲透了
>   ④ 残差 + LayerNorm
> ```
> 基础 Attention 让"每个词看上下文、更新自己"，但大模型越长、越大，这个①号零件就越贵。**Attention 升级面就是围绕①号零件做的一系列工程改造**：让长文本能放得下、让推理跑得更快、让显存不要爆。
>
> **一句话承上启下**：LayerNorm 和 FFN 解决的是"训练稳不稳、表达够不够"；Attention 升级面解决的是"长上下文能不能扛、推理成本能不能降"。

---

## 〇、先搞懂：传统 Attention 到底出了什么问题？

> [!warning]+ 这节是后面所有升级的动机——不知道"疼在哪"，就搞不懂为什么要动刀
> 传统 Multi-Head Self-Attention（标准注意力）在论文里很优雅，但放到今天几十亿、几百亿参数的大模型里，主要疼在三个地方。

### 〇.1 疼点一：上下文长度被"平方复杂度"锁死

标准 Self-Attention 的核心运算是：

$$
\text{Attention}(Q,K,V)=\text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V
$$

其中 $QK^T$ 这一步，序列长度是 $n$ 时，矩阵大小是 $n \times n$。

> [!note]+ 复杂度是 $O(n^2)$，不是线性增长
> - 序列长 1K → 注意力矩阵 1M 个元素
> - 序列长 8K → 注意力矩阵 64M 个元素
> - 序列长 100K → 注意力矩阵 100 亿个元素
>
> 上下文长度每翻一倍，显存和计算量都翻四倍。这就是为什么早期 GPT 只支持 2K、4K，长上下文是后来才逐渐被攻破的。

### 〇.2 疼点二：推理时 KV Cache 占显存，而且越涨越大

大模型推理（生成下一个 token）时，为了不用每次都重新算前面所有词，会把已经算好的 **Key（K）和 Value（V）** 缓存起来，叫 **KV Cache**。

> [!tip]+ KV Cache 是什么？——给已经看过的上下文"拍照存档"
> 生成第 $n$ 个词时，模型需要看前面 $1 \sim n-1$ 个词。如果每次从头算，前面 $n-1$ 个词要重复算无数次。KV Cache 就是把这些已经算好的 K、V 向量存进显存，下次直接用。
>
> **代价**：序列越长、层数越多、头数越多，KV Cache 就越大。它往往是推理时显存占用的头号大户。

标准 Multi-Head Attention 里，**每个头都有自己独立的 K 和 V**。头数一多，KV Cache 就按头数倍膨胀。

### 〇.3 疼点三：计算访存比低，GPU 算得快但等显存

注意力运算不是单纯的"矩阵乘"，中间有大量读写显存（HBM）的操作：

- 算 $QK^T$ → 写一次 $n \times n$ 矩阵
- 算 softmax → 读一次、写一次
- 乘 $V$ → 再读一次

> [!abstract]+ 为什么慢？——GPU 算力很猛，但被显存带宽拖后腿
> 现代 GPU 做矩阵乘法的算力很高，但读写 HBM（高带宽显存）相对慢。Attention 的中间矩阵 $n \times n$ 很大，导致 GPU 经常"算完等一下、再算再等一下"，实际利用率上不去。
>
> 这就像你心算很快，但每算一步都要翻一本厚书查数据，整体速度被翻书速度卡死。

### 〇.4 一句话总结三个疼点

| 疼点 | 通俗说法 | 具体表现 |
|---|---|---|
| 上下文长度受限 | 越长越贵，贵到平方级 | $O(n^2)$ 的注意力矩阵 |
| 推理显存大 | KV Cache 是显存黑洞 | 每个头一份 K/V，层数 × 头数 × 序列长 |
| 速度慢 | GPU 被显存带宽拖住 | 中间矩阵反复读写 HBM |

> [!warning]+ 后面所有升级，都可以归到这两类目标里
> 1. **提升上下文长度**：让 $n$ 可以很大，但代价不要平方爆炸。
> 2. **加速、减少显存占用**：让 KV Cache 变小，让 Attention 计算更贴近硬件。

---

## 一、Attention 升级路线的"地图"

> [!tip]+ 先看地图再进巷子：现代 Attention 升级可以分成 6 个大方向
> 面试题 PDF 里列了 6 类变体/方向，下面按"工程上最常用"到"更偏研究"排序：

| 方向 | 核心思路 | 代表技术/模型 | 解决的主要疼点 |
|---|---|---|---|
| **MQA（Multi-Query Attention）** | 所有头共享同一组 K/V | PaLM、ChatGLM2、Falcon | 显存占用（KV Cache） |
| **GQA（Grouped-Query Attention）** | 头分组，每组共享 K/V | LLaMA2-70B、LLaMA3、ChatGLM2 | 在 MQA 和 MHA 之间折中 |
| **FlashAttention** | 分块 softmax + 重计算，省 HBM 用 SRAM | LLaMA、Falcon 广泛采用 | 速度、显存带宽 |
| **并行 Transformer Block** | Attention 和 FFN 并行而非串行 | Falcon、PaLM | 训练速度 |
| 稀疏 Attention | 不让每个词看所有词，只看一部分 | Longformer、BigBird | 上下文长度 |
| 线性化 Attention | 把 softmax 用核技巧改成线性复杂度 | Performer、Linear Attention | 上下文长度 |

> [!info]+ 本篇重点讲前四个，因为它们是当前主流大模型里**落地最广泛、面试最常问**的；稀疏和线性化属于更专门的变体，先知道方向即可。

---

## 二、Multi-Query Attention（MQA）：所有头共享 K/V

### 2.1 为什么要从 Multi-Head 改成 Multi-Query？

> [!warning]+ 标准 Multi-Head Attention 的 KV Cache 为什么那么大？
> 假设：
> - 头数 $h = 32$
> - 每个头的维度 $d_k = 128$
> - 序列长度 $n = 4096$
> - 层数 $L = 32$
>
> 每层、每个 token 的 KV Cache 大小 = $h \times d_k \times 2$（K 和 V 各一份）。
> 再乘以序列长和层数，总量非常可观。
>
> **关键观察**：每个头都存一份 K/V，但这些 K/V 真的有必要各不相同吗？**能不能让多个头共用一份 K/V，只保留各自的 Query？**

### 2.2 MQA 的核心结构

**Multi-Query Attention** 的做法：**所有注意力头共享同一组 K 和 V，每个头保留自己的 Q**。

```
标准 Multi-Head Attention（MHA）：
    Q₁  K₁  V₁      Q₂  K₂  V₂      Q₃  K₃  V₃     ... 每个头有自己的 Q/K/V
    │   │   │       │   │   │       │   │   │
    └───┴───┘       └───┴───┘       └───┴───┘
      头 1            头 2            头 3

Multi-Query Attention（MQA）：
    Q₁  Q₂  Q₃      ← 每个头保留自己的 Query
    │   │   │
    └───┼───┘
        │
    K   V            ← 所有头共享同一组 K/V
```

> [!note]+ 公式上怎么理解？
> 标准 MHA 中，每个头 $i$ 有自己的投影矩阵 $W_i^K, W_i^V$。
> MQA 中，所有头共用同一套 $W^K, W^V$，因此生成的 K、V 完全相同；只有 Q 还按头分开。
>
> 这相当于：**Query 还是多头并行提问题，但答案库（K/V）只建一份，大家共享。**

### 2.3 MQA 的好处与代价

**好处**：
- **KV Cache 大幅缩小**：原来每层存 $h$ 份 K/V，现在只存 1 份。头数越多，省得越狠。
- **推理速度提升**：显存占用小了，可以塞更大的 batch，吞吐更高；内存带宽压力也小了。

**代价**：
- **模型容量轻微损失**：K/V 的表达能力从"每个头定制"变成"所有头共享"，理论上会有一点点效果下降。
- **需要在训练时直接用 MQA**，而不是训完 MHA 再改。否则效果会明显掉。

> [!example]+ 生活比喻：多头查资料 vs 共用资料库
> 想象一个研究团队有 32 个研究员（32 个头）。
> - **MHA**：每个研究员家里都建了一个图书馆（K/V），想查什么随时查，但 32 个图书馆房租很贵。
> - **MQA**：全组只建一个公共图书馆（共享 K/V），每个研究员保留自己的问题清单（Q）。房租省了很多，查资料速度也快了；但缺点是所有人看的都是同一套资料，某些专门视角可能受限。
>
> 实践发现：这个"公共图书馆"对最终研究质量影响很小，但房租（显存）降了一大截，所以非常划算。

### 2.4 哪些模型用了 MQA？

| 模型 | 用法 | 备注 |
|---|---|---|
| **PaLM** | 使用 MQA | Google 540B 大模型，加速推理 |
| **ChatGLM2-6B** | 使用 MQA | 在 6B 规模验证 MQA 可行性 |
| **Falcon** | 使用 MQA | 开源模型代表 |

> [!tip]+ 面试常考点：MQA 是在"训练时"就用，还是"推理时"转换？
> **答案是训练时就用**。因为模型要学习"多个 Query 共享同一套 K/V"的表示。如果先训标准 MHA，再强行把 K/V 平均/共享，效果会掉很多。

---

## 三、Grouped-Query Attention（GQA）：MHA 和 MQA 的中间态

### 3.1 为什么还需要 GQA？

> [!warning]+ MQA 走太远了？
> MQA 把 K/V 共享到"所有头一份"，虽然省显存，但共享得太狠，模型容量确实有一点点损失。
> 研究者就想：**能不能不要一刀切，而是分组共享？**
>
> 例如 32 个头分成 8 组，每组 4 个头共享一份 K/V。这样 KV Cache 变成原来的 $1/8$，但表达能力比 MQA 强。

### 3.2 GQA 的核心结构

**Grouped-Query Attention**：把 $h$ 个头分成 $g$ 个组，**每组内的头共享 K/V，不同组之间 K/V 不同**。

```
MHA：Q₁K₁V₁  Q₂K₂V₂  Q₃K₃V₃  Q₄K₄V₄  ...  32 组 K/V
GQA（4 头 1 组，共 8 组）：
    Q₁Q₂Q₃Q₄  共享 K₁V₁
    Q₅Q₆Q₇Q₈  共享 K₂V₂
    ...
    共 8 组 K/V
MQA：Q₁Q₂...Q₃₂  全部共享 K₁V₁   共 1 组 K/V
```

> [!note]+ GQA 是 MHA 和 MQA 的连续谱
> - $g = h$：每个头一组 → 退化成标准 MHA。
> - $g = 1$：所有头一组 → 退化成 MQA。
> - $1 < g < h$：中间态，按需选择。
>
> 所以 GQA 的灵活之处在于：**你可以根据显存预算和效果要求，调这个"组数"旋钮。**

### 3.3 GQA 的好处

| 指标 | MHA | GQA | MQA |
|---|---|---|---|
| KV Cache 大小 | 最大 | 中等 | 最小 |
| 表达能力 | 最强 | 较强 | 较弱 |
| 推理速度 | 较慢 | 较快 | 最快 |
| 训练稳定性 | 好 | 好 | 需小心 |

> [!info]+ 为什么 LLaMA2-70B、LLaMA3 用 GQA 而不是 MQA？
> 大模型参数越多，对表达能力越敏感。70B 级别用 MQA 可能效果掉得明显；用 GQA 分组共享，既享受了大部分显存节省，又保留了更多表达能力。
>
> 这是典型的"中间路线"：不要最左、不要最右，取折中。

### 3.4 哪些模型用了 GQA？

| 模型 | 用法 |
|---|---|
| **LLaMA2-34B / 70B** | 使用 GQA |
| **LLaMA3 系列** | 使用 GQA |
| **ChatGLM2** | 部分结构使用 GQA |

---

## 四、FlashAttention：不降低精度，却让 Attention 算得更快更省

### 4.1 FlashAttention 在解决什么问题？

> [!warning]+ 前面 MQA/GQA 是"减少要算的东西"；FlashAttention 是"让已有的计算更贴近硬件"
> 标准 Attention 的中间矩阵 $S = QK^T$ 和 $P = \text{softmax}(S)$ 都很大，需要反复读写 HBM。
>
> FlashAttention 的核心洞察：**Attention 的结果其实可以分块算，不需要一次性把整个 $n \times n$ 矩阵塞进显存。**

### 4.2 核心思想：分块 softmax + 重计算

标准 softmax 是全局操作：

$$
\text{softmax}(x_i) = \frac{e^{x_i}}{\sum_j e^{x_j}}
$$

分母需要所有 $j$ 的信息。如果把它切成一小块一小块算， softmax 的分母会缺失全局信息。

> [!tip]+ FlashAttention 的 trick：用"在线 softmax"技巧，把全局分母拆成逐步更新
> 假设把序列分成若干块，每次只算一小块。可以维护两个变量：
> - 当前见过的最大分数 $m$（用于数值稳定）
> - 当前累积的归一化分母 $l$
>
> 每来一个新块，就用这两个变量更新旧块的结果，最终得到和全局 softmax 完全一致的输出。
>
> **关键**：数学上严格等价，只是换了计算顺序。

### 4.3 为什么能省显存、提速？

> [!abstract]+ 把大块切小，放进 SRAM 里算
> GPU 内部有更快的片上存储 **SRAM**，比 HBM 快很多，但容量小。FlashAttention 把 $Q, K, V$ 切成能塞进 SRAM 的小块，在 SRAM 里完成：
> 1. 算局部 $QK^T$
> 2. 算局部 softmax（带在线归一化）
> 3. 乘 V 累加
>
> 这样**不需要把巨大的 $n \times n$ 注意力矩阵写回 HBM**，省下了大量显存读写。
>
> 作为代价，反向传播时需要的中间值被"重计算"（recompute）而不是缓存，但重计算比读 HBM 还快，所以整体仍然赚。

### 4.4 FlashAttention 的关键词

| 关键词 | 含义 |
|---|---|
| **HBM** | 高带宽显存，容量大但慢 |
| **SRAM** | GPU 片上高速缓存，容量小但快 |
| **分块 Softmax** | 把全局 softmax 拆成块级更新 |
| **重计算** | 反向时不存中间矩阵，需要时重新算 |
| **Kernel 融合** | 把多个小操作合成一个 CUDA kernel，减少读写 |

> [!note]+ 一句话讲透 FlashAttention
> **FlashAttention = 用分块 softmax 的数学等价形式，把 Attention 中间的大矩阵从 HBM 搬到 SRAM 里算，既省了显存又提了速度，且不损失精度。**

### 4.5 哪些模型用了 FlashAttention？

- **LLaMA / LLaMA2**
- **Falcon**
- 几乎所有现代开源/闭源大模型，只要想支持长上下文或提升推理吞吐，都会集成 FlashAttention 或其变体（FlashAttention-2、PagedAttention 等）。

---

## 五、并行 Transformer Block：把串行改成并行

### 5.1 标准 Transformer Block 是串行的

标准 Transformer 层里，Attention 和 FFN 是串行的：

```
输入
  │
  ▼
LayerNorm ──► Multi-Head Attention ──► 残差连接
  │
  ▼
LayerNorm ──► FFN ──► 残差连接
  │
输出
```

也就是说：**必须先算完 Attention，再算 FFN。**

### 5.2 并行化改造：Attention 和 FFN 同时算

并行 Transformer Block 把两个分支拆开，同时计算：

```
        输入
          │
    ┌─────┴─────┐
    ▼           ▼
LayerNorm    LayerNorm
    │           │
    ▼           ▼
Attention    FFN / MLP
    │           │
    └─────┬─────┘
          ▼
       相加 / 合并
          │
        输出
```

> [!tip]+ 为什么能提升训练速度？
> 在模型并行或张量并行的场景下，Attention 和 FFN 的计算峰谷可以互补。把它们并行执行，可以减少流水线气泡，提升 GPU 利用率。
>
> 原始论文（PaLM）报告：并行化后训练速度提升约 **15%**。

### 5.3 效果影响

| 模型规模 | 效果影响 |
|---|---|
| 小模型（如 8B） | 可能有轻微效果损失 |
| 大模型（如 62B 以上） | 效果损失基本可以忽略 |

> [!info]+ 哪些模型用了并行 Block？
> - **PaLM**
> - **Falcon**
>
> 这两个模型在训练阶段都采用了并行 Transformer Block 来加速。

---

## 六、各家大模型的 Attention 选型速查表

> [!tip]+ 面试常问：LLaMA 为什么用 SwiGLU + GQA + FlashAttention？不是某一个选择独立，而是整套工程权衡

| 模型 | Attention 类型 | 其他相关选择 |
|---|---|---|
| 原始 Transformer | Multi-Head Attention（MHA）| ReLU、LayerNorm |
| GPT-3 | MHA | GeLU |
| **LLaMA / LLaMA2-7B/13B** | MHA | SwiGLU、RMSNorm、RoPE |
| **LLaMA2-34B/70B** | **GQA** | SwiGLU、RMSNorm、RoPE |
| **LLaMA3 系列** | **GQA** | SwiGLU、RMSNorm、RoPE |
| **PaLM** | **MQA** | 并行 Block、SwiGLU |
| **Falcon** | **MQA** | 并行 Block、FlashAttention |
| **ChatGLM2-6B** | **MQA** | SwiGLU |
| **ChatGLM2** | GQA（部分）| SwiGLU |

> [!note]+ 两个容易混淆的点
> 1. **SwiGLU 是 FFN 的升级**，不是 Attention 的升级。但它和 GQA/MQA 经常一起出现在现代大模型里，所以面试会连着问。
> 2. **GQA 的"组数"是因模型而异的**：LLaMA2-70B 可能是 8 组，其他模型可能不同。关键是理解"分组共享 K/V"这个思想，而不是死记数字。

---

## 七、一句话总结

**Attention 升级 = 在大模型语境下，重新设计①号零件，让"每个词看上下文"这件事在长序列、高吞吐场景下依然可负担。**

- **传统 Attention 的三座大山**：上下文长度受 $O(n^2)$ 限制、KV Cache 占显存、HBM 带宽拖慢速度。
- **MQA**：所有头共享 K/V，KV Cache 最小，训练时就要用；代表：PaLM、ChatGLM2、Falcon。
- **GQA**：头分组共享 K/V，在 MHA 和 MQA 之间取折中；代表：LLaMA2-70B、LLaMA3。
- **FlashAttention**：分块 softmax + 重计算，把中间大矩阵从 HBM 搬到 SRAM，省显存、提速、不丢精度；现代长上下文模型几乎标配。
- **并行 Transformer Block**：Attention 和 FFN 同时算，训练速度提升约 15%；代表：PaLM、Falcon。
- **承上启下**：如果把 Transformer 一层比作一个工厂车间，LayerNorm 是质检员，FFN+激活是深加工机床，Attention 是"让工件互相看、互相校对"的传送带——本篇讲的就是怎么把这条传送带做宽、做快、做省。
