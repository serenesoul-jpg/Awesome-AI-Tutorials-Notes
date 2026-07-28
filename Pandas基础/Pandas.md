---
title: "Pandas"
date: "2026-07-28"
tags:
  - Datawhale
  - Pandas
  - Python
  - 数据处理
  - 数据分析
status: draft
---

# Pandas

## 摘要

Pandas 是 Python 数据分析中最常用的表格数据处理库。它以 `Series` 和 `DataFrame` 为核心数据结构，提供了数据读取、筛选、清洗、分组聚合、连接合并、时间序列处理和结果导出等能力。

在 [[学习路线-清洗版]] 中，Pandas 属于通用数据处理基础，建议在完成 [[Python]] 和 [[Numpy]] 后学习。它直接服务于数据分析、推荐系统、机器学习实验和业务报表处理，是从“会写 Python 脚本”走向“能处理真实数据”的关键工具。

学习 Pandas 的重点不是背 API，而是掌握一套稳定的数据处理流程：读取数据、理解字段、检查质量、清洗转换、筛选统计、分组分析、合并多表、输出结果，并把每一步写成可复现的代码。

## 正文

### 学习定位

Pandas 主要处理结构化数据，也就是类似 Excel、CSV、数据库表这种按行列组织的数据。它比 Excel 更适合自动化、批量处理和可复现分析；比纯 Numpy 更适合带字段名、索引和混合类型的数据。

这一阶段的最低完成标准：

- 能读取 CSV、Excel、JSON 等常见数据文件。
- 能理解 `Series`、`DataFrame`、索引、列名和数据类型。
- 能完成行列选择、条件筛选和排序。
- 能处理缺失值、重复值、异常值和类型转换。
- 能使用 `groupby` 做分组统计。
- 能使用 `merge`、`concat` 拼接或关联多张表。
- 能对时间字段进行解析、筛选和重采样。
- 能把分析结果导出为 CSV、Excel 或图表前置数据。

### 知识地图

| 模块 | 重点内容 | 学习目标 | 常见练习 |
|---|---|---|---|
| 数据结构 | `Series`、`DataFrame`、索引、列名 | 理解 Pandas 如何表示表格数据 | 创建学生成绩表 |
| 数据读取 | `read_csv`、`read_excel`、`read_json`、编码、分隔符 | 能正确读入常见文件 | 读取课程成绩 CSV |
| 数据查看 | `head`、`tail`、`info`、`describe`、`shape`、`dtypes` | 快速了解数据规模和字段 | 写数据检查清单 |
| 行列选择 | `loc`、`iloc`、列选择、条件筛选 | 能准确取出所需数据 | 筛选高分学生和指定列 |
| 数据清洗 | 缺失值、重复值、异常值、字符串清洗 | 能提升数据质量 | 删除重复用户、填补缺失值 |
| 类型转换 | `astype`、`to_datetime`、分类变量 | 能修正字段类型 | 将日期字符串转为时间 |
| 排序排名 | `sort_values`、`rank`、`nlargest` | 能找出 Top N 和排序结果 | 销售额排名、成绩排名 |
| 分组聚合 | `groupby`、`agg`、`transform`、`pivot_table` | 能按类别统计指标 | 按城市统计销售额 |
| 合并连接 | `merge`、`join`、`concat` | 能处理多表分析 | 用户表与订单表关联 |
| 时间序列 | 时间解析、时间筛选、重采样、滑动窗口 | 能处理按日期变化的数据 | 按月统计订单量 |
| 可视化前处理 | 汇总表、透视表、导出数据 | 能为 Matplotlib 或报表准备数据 | 输出趋势图数据 |
| 性能意识 | 向量化、避免逐行循环、合理类型 | 能写出更稳的处理代码 | 用向量化替代 `iterrows` |

### 推荐学习顺序

#### 第一阶段：读入并理解一张表

目标是建立 Pandas 的基本操作手感。

- 学习 `pd.Series` 和 `pd.DataFrame`。
- 使用 `read_csv()` 和 `read_excel()` 读取数据。
- 使用 `head()`、`info()`、`describe()`、`shape`、`dtypes` 查看数据。
- 理解行索引、列名和字段类型。
- 学会导出结果到 CSV 或 Excel。

阶段成果：

- 能读取一份 CSV 数据并说明每一列含义。
- 能写一段数据概览代码。
- 能导出清洗后的结果文件。

#### 第二阶段：筛选、排序和新增字段

目标是能从数据中取出问题相关的部分。

- 学习按列选择和多列选择。
- 学习 `loc` 和 `iloc` 的区别。
- 学习条件筛选，例如分数大于 80、日期在某范围内。
- 学习多条件组合：`&`、`|`、`~`。
- 学习新增列、修改列和删除列。
- 学习排序、排名和 Top N 筛选。

阶段成果：

- 能筛选出符合条件的用户、订单或课程记录。
- 能创建新指标列，例如总分、转化率、客单价。
- 能输出 Top N 排名表。

#### 第三阶段：数据清洗

目标是处理真实数据中的脏数据问题。

- 学习缺失值检查：`isna()`、`notna()`。
- 学习缺失值处理：删除、填充、按组填充。
- 学习重复值处理：`duplicated()`、`drop_duplicates()`。
- 学习类型转换：`astype()`、`to_numeric()`、`to_datetime()`。
- 学习字符串清洗：`str.strip()`、`str.lower()`、`str.contains()`、`str.replace()`。
- 学习异常值初步处理，例如极端值检查、范围过滤。

阶段成果：

- 能写一份基础数据质量报告。
- 能清洗一份包含缺失、重复、类型错误的数据。
- 能记录每一步清洗规则，保证可复现。

#### 第四阶段：分组统计和透视分析

目标是从明细数据得到业务指标。

- 学习 `groupby()` 的基本用法。
- 学习聚合函数：`sum`、`mean`、`count`、`nunique`、`max`、`min`。
- 学习 `agg()` 同时计算多个指标。
- 学习 `transform()` 生成组内指标。
- 学习 `pivot_table()` 做透视表。

阶段成果：

- 能按日期、城市、品类、用户分组统计指标。
- 能计算每组占比、组内排名和 Top N。
- 能输出一张用于报告的汇总表。

#### 第五阶段：多表合并和时间序列

目标是处理更接近业务场景的数据。

- 学习 `merge()` 的 `left`、`right`、`inner`、`outer` 连接。
- 理解主键、外键和重复键对合并结果的影响。
- 学习 `concat()` 纵向或横向拼接数据。
- 学习时间字段解析和时间筛选。
- 学习按日、周、月重采样或分组。

阶段成果：

- 能把用户表、订单表、商品表合并成分析宽表。
- 能检查合并前后行数是否异常。
- 能按月统计趋势指标。

### 标准数据分析流程

建议每次处理数据时按下面顺序推进：

1. 明确问题：要回答什么业务问题或学习问题。
2. 读取数据：确认文件路径、编码、分隔符和字段名。
3. 初步查看：看行数、列数、字段类型、缺失情况和样例数据。
4. 数据清洗：处理缺失、重复、类型错误、异常值和无效字段。
5. 特征构造：新增必要指标列，例如总价、时长、转化率、分组标签。
6. 筛选分析：按问题需要筛选记录、排序、分组和统计。
7. 结果验证：检查总数、均值、占比是否合理，避免合并或过滤错误。
8. 输出结果：保存表格、生成可视化前置数据或写分析报告。
9. 复盘沉淀：记录字段含义、处理规则、关键发现和下一步问题。

### 常用代码片段

读取和查看数据：

```python
import pandas as pd

df = pd.read_csv("data.csv")

print(df.shape)
print(df.head())
print(df.info())
print(df.describe())
```

筛选和新增字段：

```python
high_score = df[df["score"] >= 80]
selected = df.loc[df["city"] == "Shanghai", ["user_id", "score", "city"]]

df["passed"] = df["score"] >= 60
df["score_level"] = pd.cut(df["score"], bins=[0, 60, 80, 100], labels=["low", "mid", "high"])
```

缺失值和重复值处理：

```python
missing = df.isna().sum()

df = df.drop_duplicates()
df["age"] = df["age"].fillna(df["age"].median())
df["date"] = pd.to_datetime(df["date"], errors="coerce")
```

分组聚合：

```python
summary = (
    df.groupby("city")
      .agg(
          user_count=("user_id", "nunique"),
          order_count=("order_id", "count"),
          total_amount=("amount", "sum"),
          avg_amount=("amount", "mean"),
      )
      .reset_index()
)
```

多表合并：

```python
orders = pd.read_csv("orders.csv")
users = pd.read_csv("users.csv")

df = orders.merge(users, on="user_id", how="left")
```

时间序列统计：

```python
df["date"] = pd.to_datetime(df["date"])

monthly = (
    df.set_index("date")
      .resample("ME")
      .agg(order_count=("order_id", "count"), total_amount=("amount", "sum"))
      .reset_index()
)
```

### 练习清单

- [ ] 读取一份 CSV 文件，并输出 `shape`、`head()`、`info()`、`describe()`。
- [ ] 选择指定列，并筛选出满足条件的行。
- [ ] 新增一列业务指标，例如总价、平均分、是否及格。
- [ ] 处理缺失值：统计缺失数量、选择删除或填充。
- [ ] 处理重复值：找出重复记录并去重。
- [ ] 将日期字符串转为 datetime 类型。
- [ ] 按类别分组，计算数量、均值、总和和唯一值数量。
- [ ] 用 `pivot_table()` 生成一张透视表。
- [ ] 合并两张表，并检查合并前后行数变化。
- [ ] 按月统计趋势指标。
- [ ] 导出清洗后的 CSV 或 Excel 文件。
- [ ] 写一篇 Pandas 数据清洗复盘笔记。

### 项目建议

#### 销售数据分析

输入订单明细表，完成以下任务：

- 清洗订单日期、销售额、地区、品类等字段。
- 统计总销售额、订单数、客单价。
- 按月、地区、品类分组分析。
- 找出销售额 Top N 商品或地区。
- 输出一份汇总表和分析结论。

#### 用户行为分析

输入用户行为日志，完成以下任务：

- 解析用户 ID、行为类型、商品 ID、时间字段。
- 统计浏览、点击、收藏、购买等行为次数。
- 计算转化率和用户活跃度。
- 按日期观察行为趋势。
- 找出高活跃用户和高热度商品。

#### 课程成绩分析

输入学生成绩表，完成以下任务：

- 清洗缺失成绩和异常分数。
- 计算每个学生总分、平均分和排名。
- 计算每门课平均分、最高分和最低分。
- 按班级或分数段统计人数。
- 输出需要重点复习的科目列表。

### 常见误区

- 把 Pandas 当 Excel 手动操作：Pandas 的优势是可复现和批量处理，每一步都应该尽量写成代码。
- 忽略字段类型：数字被读成字符串、日期没有转为 datetime，会导致排序、统计和筛选出错。
- 滥用逐行循环：很多 `iterrows()` 能做的事情，都应该优先考虑向量化、`groupby` 或 `apply`。
- 合并后不检查行数：多表连接很容易因为重复键造成行数膨胀。
- 不记录清洗规则：数据分析结果是否可信，很大程度取决于清洗规则是否明确。

### 与后续课程的衔接

| 后续方向 | Pandas 中最需要掌握的部分 | 原因 |
|---|---|---|
| 数据分析 | 清洗、分组、透视表、时间序列、导出 | 业务分析通常围绕表格数据展开 |
| 机器学习 | 特征选择、缺失值处理、类型转换、训练集构造 | 建模前需要把原始数据整理成特征矩阵 |
| 推荐系统 | 用户行为日志、曝光点击数据、分组统计、多表合并 | 推荐系统实验依赖大量行为数据处理 |
| NLP | 标注数据表、文本字段清洗、标签统计 | 文本任务常用 DataFrame 管理样本和标签 |
| 大数据开发 | SQL 思维、多表关联、指标聚合 | Pandas 可以帮助理解离线数仓和指标加工逻辑 |
| 可视化 | 聚合表、趋势表、分类统计 | Matplotlib、Seaborn 绘图前通常需要 Pandas 整理数据 |

## 相关链接

### 主要课程

| 资料 | 类型 | 适合用途 | 链接 |
|---|---|---|---|
| Joyful Pandas | Datawhale 课程 | 系统入门主线 | [Content](https://inter.joyfulpandas.datawhale.club/Content/index.html) |
| Pandas 核心内容总结 | 视频教程 | 快速建立整体印象 | [Bilibili](https://www.bilibili.com/video/BV1rt4y1W769/) |

### 补充资料

| 资料 | 类型 | 推荐理由 | 链接 |
|---|---|---|---|
| Pandas 官方文档 | 官方文档 | API 查询和权威说明 | [Pandas Documentation](https://pandas.pydata.org/docs/) |
| 10 minutes to pandas | 官方入门 | 快速熟悉核心操作 | [User Guide](https://pandas.pydata.org/docs/user_guide/10min.html) |
| Pandas User Guide | 官方指南 | 适合系统补齐索引、合并、分组等专题 | [User Guide](https://pandas.pydata.org/docs/user_guide/index.html) |
| Python Data Science Handbook - Pandas | 免费书籍章节 | 适合衔接数据科学实践 | [Data Manipulation with Pandas](https://jakevdp.github.io/PythonDataScienceHandbook/03.00-introduction-to-pandas.html) |
| Practical Business Python | 实战文章 | 适合学习业务数据处理案例 | [Practical Business Python](https://pbpython.com/) |

### 相关笔记

- [[Python]]
- [[Numpy]]
- [[学习路线-清洗版]]
- [[Datawhale人工智能培养方案-课程摘要]]
