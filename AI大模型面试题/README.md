# AI大模型面试题库

> 精心整理的AI大模型面试题PDF合集，涵盖基础理论、微调技术、RAG、部署、分布式训练等各个方面

## 📚 内容结构

### 01_基础理论 (13个PDF)
- 大模型基础面、进阶面
- Layer Normalization、Attention机制
- 激活函数、损失函数、位置编码
- Transformer架构
- Tokenizer、浮点数、相似度函数

### 02_预训练与微调 (12个PDF)
- PEFT参数高效微调
- LoRA系列（原理、实践、PEFT库使用）
- Adapter微调、Prompt Learning
- 增量预训练、二次预训练
- 中文适配（tokenization、继续预训练、指令微调）

### 03_RAG检索增强 (16个PDF)
- RAG基础、优化策略、评测
- LangChain应用与实战
- 向量库文档对话
- PDF解析、版面分析、表格识别
- 文本分块、召回优化、负样本挖掘
- Graph RAG、RAG Fusion
- 多轮对话记忆优化

### 04_推理与部署 (10个PDF)
- 大模型推理面、推理性能
- 显存问题与优化策略
- vLLM、PagedAttention
- Faster Transformer、LightLLM、SwiftInfer
- StreamingLLM（待OCR处理）
- 推理加速技术

### 05_分布式训练 (11个PDF)
- 分布式训练基础与故障恢复
- 流水线并行、数据并行
- DataParallel、DistributedDataParallel
- torch.multiprocessing详解
- DeepSpeed、ZeRO、FSDP
- AMP混合精度训练
- accelerate分布式训练

### 06_强化学习 (4个PDF)
- 强化学习基础面
- RLHF及其变种
- PPO算法
- 强化学习在NLP中的应用

### 07_模型评测 (14个PDF)
- 模型评测方法
- LLMs对比
- 幻觉问题（识别、缓解）
- 蒸馏技术
- 量化技术、bitsandbytes
- MOE架构
- NLP Trick、其他Trick
- 命名实体识别、文本分类、文本摘要
- 数据泄露问题

### 08_多模态与Agent (2个PDF)
- 多模态常见面试题
- Agent系统

### 09_经典模型 (3个PDF)
- GPT系列
- LLaMA系列
- 百川系列（7B、13B、53B、baichuan2）

### 10_工程实践 (26个PDF)
#### 综合面试题
- 大模型面试题与答案（多版本）
- LLMs面试问题合集
- 大厂面试八股
- 校招面试题
- 面试经验

#### 实践技巧
- 训练经验、训练集构建
- SFT数据生成
- transformers操作
- 向量检索
- 软硬件配置

### 11_传统ML基础 (2个PDF)
- 机器学习面试八股（升级版）
- 深度学习面试八股（升级版）

### 12_计算机基础
- *(待补充)*

## 📖 使用说明

### 文件格式
- 所有文件均为原始PDF格式，保证最佳阅读体验
- 每个PDF都是独立主题，可单独学习

### 推荐学习路径

**基础篇**（适合入门）
1. 01_基础理论 → 大模型基础面
2. 01_基础理论 → Transformer架构
3. 01_基础理论 → Attention机制

**进阶篇**（深入技术）
1. 02_预训练与微调 → PEFT与LoRA系列
2. 03_RAG检索增强 → RAG基础与优化
3. 04_推理与部署 → 推理优化与显存管理
4. 05_分布式训练 → DeepSpeed与ZeRO

**面试冲刺**
1. 10_工程实践 → 综合面试题
2. 11_传统ML基础 → 机器学习/深度学习八股
3. 各专题目录 → 对应技术面试题

## 🔍 快速查找

使用Obsidian的全局搜索功能（Cmd/Ctrl + Shift + F）可以快速定位：
- 搜索关键词：如"LoRA"、"RAG"、"推理"等
- 搜索技术名：如"vLLM"、"DeepSpeed"、"PEFT"等
- 搜索问题：如"显存"、"加速"、"优化"等

## 📊 统计信息

- **总文件数**: 113个PDF
- **总大小**: 约300MB
- **来源**: AiGC面试宝典等优质资源
- **更新时间**: 2023-2024年

## 🎯 后续计划

- [ ] 补充计算机基础相关PDF
- [ ] StreamingLLM PDF OCR处理
- [ ] 添加更多2024年最新技术内容
- [ ] 创建思维导图索引

## 📝 说明

本资料库仅供个人学习使用，所有PDF来源于公开资源。
