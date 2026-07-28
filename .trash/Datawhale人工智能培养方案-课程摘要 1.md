---
title: "Datawhale人工智能培养方案-课程摘要"
source: "https://www.datawhale.cn/learn/summary/40"
author:
published:
created: 2026-07-28
description: "Datawhale 是国内最大的 AI 开源学习社区，覆盖海内外2000多所院校，吸引具有影响力的顶尖学者、知名教授、企业家、青年贡献者等在此分享知识和远见，加快高校和产业的链接，持续推动AI人才培养。"
tags:
  - "clippings"
---
[课程封面图](https://datawhale-business.oss-cn-hangzhou.aliyuncs.com/3659/dashboard/1734000354979/%E5%87%A1%E5%B0%94%E8%B5%9B%E6%96%87%E5%AD%A6%E8%B6%A3%E5%91%B3%E5%85%AC%E4%BC%97%E5%8F%B7%E9%A6%96%E5%9B%BE+%281%29.jpg)

## Datawhale人工智能培养方案

5分

分享

### 课程简介

```
Datawhale人工智能培养方案
```

### 课程摘要

💡

Note

版本号：V2.0，最近更新于2024年12月12日

## 🍭 前言

本培养方案是Datawhale的小伙伴们多年以来的积累，以期许能构建出一套完善的人工智能课程体系，帮助初涉人工智能的你（也是曾经的我们）提供一份切实可行的学习路线。本培养方案按照专业方向进行编排，每个专业方向均包含以下几块内容：

- 🍿 故事汇：通过讲故事的方式，展现该方向从业人员一天的生活，以此来让你直观感受理应具备的知识以及知识的具体运用场景；
- 🗒 课程表：按照课程性质、课程类型列出课程，其中课程的排列顺序即为本培养方案推荐的学习顺序。

课表中的课程按照性质分为以下几类：

- 基础：基础课是该方向从业人员理应具备的基本素养，建议熟练掌握；
- 必修：必修课是该方向的专属课程，建议熟练掌握；
- 选修：选修课是该方向在日常工作中可能会用到的额外知识，可选择性学习；
- 实践：实践课是对必修课中所学知识的综合运用，可选择性学习。

诚挚欢迎任何有意向为本培养方案贡献新课程或者完善现有课程的同学加入，具体请联系 [Datawhale开源项目管理委员会](https://github.com/datawhalechina/DOPMC) 负责人谢文睿（微信：at-Sm1les），本培养方案由 [Datawhale开源项目管理委员会](https://github.com/datawhalechina/DOPMC) 制定并发布，获取最新版请关注微信公众号：Datawhale，回复“培养方案”。

## 🧱 专业方向

## 📃 自然语言处理（Natural Language Processing，NLP）

💡

故事汇 🍿

《自然语言处理算法工程师的一天》

小文，一名工作经验两年半的NLP算法工程师，平时最擅长使用Ctrl键和其他键的组合操作。

这天早上来到公司后，小文刚从书包掏出电脑准备开始摸鱼，结果PM（产品经理）突然就杀到工位来了，小文心想这是线上模型又出Case了？

好在是虚惊一场，原来PM是来拉他去参加一个新项目的启动会，在会上PM提出想给公司APP上的视频增加一个叫“节点摘要”的东西，也就是在视频的下方列出各个关键节点的内容摘要和起止时间，方便用户快速了解视频的大纲并快进到自己想看的地方。小文听后觉得这个项目有搞头，爽快地接下了这个需求。

小文回到工位后，打开电脑，打开终端，登录进Linux系统的开发机，连接上本地的VSCode，开始用 **Python** 编写批量捞取视频数据的 **Hadoop** 脚本。小文随机抽样了一批数据，通过摸底分析，再结合自己对需求的理解，与PM共同讨论制定了第一期算法所要达到的目标、排期以及算法上线的评估标准，在打破PM不切实际的幻想同时又给了他一些盼头。

做完这些前期准备工作后，小文便开始撰写技术方案并跟Leader进行汇报。凭借着扎实的 **NLP基础** 以及对最新技术的调研和分析，小文很快拟出了以下几套方案：

- 方案一：用信息抽取的方法直接从字幕中抽取起始时间和摘要，优点是技术难度和资源消耗均低，缺点是抽取出的摘要效果受字幕质量直接影响；
- 方案二：先用信息抽取抽取的方法抽取各个关键节点的起止时间，然后依此对字幕分段，接着用文本生成的方法对每段字幕生成摘要，优点是效果会优于方案一，缺点是技术难度和资源消耗均高于方案一；
- 方案三：仅用一个文本生成模型生成出各个关键节点的内容摘要和起止时间，优点是效果最好，且仅用了一个模型，易于维护，缺点是技术难度和资源消耗最高。

Leader收到小文的技术方案后，对其中的细节做了些许修订，最后综合当前的人力、资源、排期等各种因素，与小文商定的结论是以上方案的可行性都没问题，但是需要依次分阶段进行。

技术方案敲定后，小文便开始着手准备模型训练所需的数据，经过数据预处理、撰写数据标注文档、对接数据标注团队、培训标注人员、验收标注数据等一系列工作后，数据终于准备完毕。

按照计划，小文首先尝试的是方案一，不出所料，小文仅基于信息抽取领域最新的SOTA模型做了简单的任务适配后，便训出了一个效果达标的模型，于是开始走模型上线流程，其主要包括模型封装、性能测试、刷库上线、小流量实验，经过一段时间的小流量对比实验观测后发现实验指标符合预期，于是开始全量上线，至此小文的第一期收益已收入囊中。

由于方案一是纯抽取的方案，所以在全量上线后，PM也发现了很多因为字幕错字导致摘要也错字的情况，于是开始跟小文报Case。好在这一切尽在小文及其Leader的预期之中，小文安抚完PM以后便开始了算法的二期迭代，也就是开始尝试方案二。

方案二相对于方案一就没那么顺利了，由于文本生成的不稳定性，在解决了一些老问题之后又引入了一些新的问题，比如由分段独立生成摘要导致的连续两个摘要之间语义不连贯。不过作为一名练习时长两年半的NLP算法工程师，这对小文来说已经习以为常了，通过对Case的拆解和分析以及大量的实验，大部分问题均被小文分别用数据、模型、前处理、后处理等手段给逐个解决了，很快方案二的模型效果再次达到了上线标准，到此小文在这个项目的第二期收益也斩获到手。

经过前两期的迭代，目前线上视频摘要的用户体验已经趋于完善，但不满现状的PM又开始发挥了新的想象力，找到小文说：“咱们能不能每个视频生成多条不同时间线的摘要，然后结合用户画像选择性展示用户最感兴趣的那条时间线？”

小文听完后虽然认可PM的想法，且方案三正好能满足这个需求，但是经过生成模型的折磨后，小文并没有敢答应下来，因为根据他在做方案二期间的实验观察，现阶段的生成模型很难保证方案三的可行性，于是果断拒绝了PM的需求，继续迭代方案二，直到第二天：OpenAI发布 **ChatGPT**......

### 🗒 课程表

<table><tbody><tr><td>课程性质</td><td>课程类型</td><td>课程名</td><td>课程资料</td></tr><tr><td rowspan="5">基础</td><td>Python基础</td><td>聪明办法学Python</td><td><a href="https://github.com/datawhalechina/learn-python-the-smart-way-v2">文字教程</a> / <a href="https://www.bilibili.com/video/BV1x44y1w76d">视频教程</a></td></tr><tr><td>机器学习理论</td><td>吃瓜教程</td><td><a href="https://www.datawhale.cn/learn/summary/2">文字教程</a> / <a href="https://www.bilibili.com/video/BV1Mh411e7VU">视频教程</a><br><br>配套教材：《机器学习公式详解（第2版）》<br><br>作者：谢文睿、秦州、贾彬彬<br><br>出版社：人民邮电出版社</td></tr><tr><td>机器学习实践</td><td>西瓜书代码实战</td><td><a href="https://github.com/datawhalechina/machine-learning-toy-code">文字教程</a> / <a href="http://www.bilibili.com/video/BV1r3pieDE42">视频教程</a></td></tr><tr><td>深度学习理论</td><td>李宏毅深度学习教程</td><td><a href="https://github.com/datawhalechina/leedl-tutorial">文字教程</a><br><br>配套教材：《深度学习详解》<br><br>作者：王琦、杨毅远、江季<br><br>出版社：人民邮电出版社</td></tr><tr><td>深度学习实践</td><td>深入浅出PyTorch</td><td><a href="https://github.com/datawhalechina/thorough-pytorch">文字教程</a> / <a href="https://www.bilibili.com/video/BV1L44y1472Z">视频教程</a></td></tr><tr><td>必修</td><td>大模型（LLM）基础</td><td>大模型（LLM）原理与实践</td><td><a href="https://github.com/datawhalechina/self-llm">文字教程</a></td></tr><tr><td rowspan="4">选修</td><td>强化学习基础</td><td>强化学习教程</td><td><a href="https://github.com/datawhalechina/easy-rl">文字教程</a><br><br>配套教材：《Easy RL：强化学习教程》<br><br>作者：王琦、杨毅远、江季<br><br>出版社：人民邮电出版社</td></tr><tr><td>Pandas基础</td><td>Pandas数据处理与分析</td><td><a href="https://github.com/datawhalechina/joyful-pandas">文字教程</a><br><br>配套教材：《pandas数据处理与分析》<br><br>作者：耿远昊<br><br>出版社：人民邮电出版社</td></tr><tr><td>SQL基础</td><td>奇妙的SQL</td><td><a href="https://github.com/datawhalechina/wonderful-sql">文字教程</a></td></tr><tr><td>大数据开发基础</td><td>妙趣横生大数据</td><td><a href="https://github.com/datawhalechina/juicy-bigdata">文字教程</a></td></tr><tr><td rowspan="6">实践</td><td rowspan="4">大语言模型（LLM）实践</td><td>ChatGPT原理与实践</td><td><a href="https://github.com/datawhalechina/hugging-llm">文字教程</a><br><br>配套教材：《ChatGPT原理与应用开发》<br><br>作者：郝少春、黄玉琳、易华挥<br><br>出版社：人民邮电出版社</td></tr><tr><td>面向开发者的Prompt工程</td><td><a href="https://github.com/datawhalechina/llm-cookbook">文字教程</a></td></tr><tr><td>Prompt从入门到应用</td><td><a href="https://linklearner.com/lesson/1/summary">文字教程</a></td></tr><tr><td>Prompt手册</td><td><a href="https://datawhaler.feishu.cn/wiki/BhVQw3FlFitUTAkS4oXcSyJanph">AI Prompt 工程师认证&学习指南</a></td></tr><tr><td>文本分类</td><td>零基础入门NLP - 新闻文本分类</td><td><a href="https://github.com/datawhalechina/team-learning-nlp/tree/master/NewsTextClassification">教程地址</a></td></tr><tr><td>其他</td><td>数据竞赛Baseline & Topline分享</td><td><a href="https://github.com/datawhalechina/competition-baseline">教程地址</a></td></tr></tbody></table>

## 🛍 推荐系统（Recommender System，RS）

💡

故事汇 🍿

《推荐系统算法工程师的一天》

作者：罗如意

小明，一名工作经验两年半的推荐算法工程师，每天来到公司的第一件事情就是打开BI报表，看一下大盘核心指标走向如何，如果指标波动较大，可能会从不同用户维度、曝光内容等维度继续下钻分析是否是某个人群或者某类物料导致的波动。

如果BI报表中的核心指标波动符合预期，接下来会打开AB实验平台，看一下前几天刚上线的一个 **召回** 模型实验效果。在网页还在加载的过程中，小明心里对于这个召回实验的预期是，点击率和时长都涨。打开AB实验报表发现点击率指标涨了，但是时长指标提升不明显，甚至有点微跌的趋势。小明对于这个实验现象感觉不符合预期，立马打开了数据分析平台，疯狂写了多个 **SQL** ，并把实验结果复制到 **Excel** 中画图分析，经过大量的分析之后发现，实验组在实验期间短文本内容曝光占比突增，并且 **精排** 对这些短文本的打分也相对较高。此时小明好想发现了什么问题，实验组召回模型更容易召回短文本，于是他继续分析这路召回为什么召回了这么多短文本的......经过了大量的样本、特征、召回策略的分析，最终找到最有可能的原因，并将其改进后，重新上线了新版的模型，等明天再继续观察一下实验，此时小明暗暗窃喜，明天指标会都涨了，这时候基本可以准备吃午饭了。

吃完午饭，午休了一会儿又开始继续搬砖，打开代办事项列表发现精排模型需要对于新用户进行优化，并且还挺高优的。此时小明心里已经有了初步的方案，但是为了紧跟前沿，小明首先是打开知乎看看是否有大佬分享了优化新用户的创新方法，浏览了一两个小时的知乎之后，结合自己储备的知识，确定了2-3种方案之后，开始对当前的新用户的日志数据进行分析，最终确定了一种方案。对于当前确定的方案，需要构造样本、构造特征，对于简单的基础特征直接使用SQL快速开发，对于复杂的特征、样本采样等会使用Scala写 **Spark** 任务，特征和样本的开发时间可能会分几天去开发，短时间开发不完。

小明看到日程里面晚上还有个产品的需求会，晚上早早的就去吃饭了，吃完饭之后小明和同时绕着园区逛了几圈消消食，离开会还有10分钟了，小明就急急忙忙的上楼带上电脑去会议室了。这次产品又有个比较简单的需求，需要考虑推荐内容的画风，首刷内容中搞笑类的内容至少要有一个，并且只能出现在第二个位置。对于这个简单的需求，小明给产品的排期为1天。

晚上开完会后，也到8点了，回到工位后梳理了一下最近要做的事情，并且按照优先级重新排序了一下另一天要做的事情，最后打开知乎看看有没有大佬总结的最新论文或者打开之前没有看完的论文接着看，9点左右就准备下班回家了。

### 🗒 课程表

<table><tbody><tr><td>课程性质</td><td>课程类型</td><td>课程名</td><td>课程资料</td></tr><tr><td rowspan="7">基础</td><td>Python基础</td><td>聪明办法学Python</td><td><a href="https://github.com/datawhalechina/learn-python-the-smart-way-v2">文字教程</a> / <a href="https://www.bilibili.com/video/BV1x44y1w76d">视频教程</a></td></tr><tr><td>Pandas基础</td><td>Pandas数据处理与分析</td><td><a href="https://github.com/datawhalechina/joyful-pandas">文字教程</a><br><br>配套教材：《pandas数据处理与分析》<br><br>作者：耿远昊<br><br>出版社：人民邮电出版社</td></tr><tr><td>NumPy基础</td><td>巨硬的NumPy</td><td><a href="https://github.com/datawhalechina/powerful-numpy">文字教程</a></td></tr><tr><td>机器学习理论</td><td>吃瓜教程</td><td><a href="https://www.datawhale.cn/learn/summary/2">文字教程</a> / <a href="https://www.bilibili.com/video/BV1Mh411e7VU">视频教程</a><br><br>配套教材：《机器学习公式详解（第2版）》<br><br>作者：谢文睿、秦州、贾彬彬<br><br>出版社：人民邮电出版社</td></tr><tr><td>机器学习实践</td><td>西瓜书代码实战</td><td><a href="https://github.com/datawhalechina/machine-learning-toy-code">文字教程</a> / <a href="http://www.bilibili.com/video/BV1r3pieDE42">视频教程</a></td></tr><tr><td>深度学习理论</td><td>李宏毅深度学习教程</td><td><a href="https://github.com/datawhalechina/leedl-tutorial">文字教程</a><br><br>配套教材：《深度学习详解》<br><br>作者：王琦、杨毅远、江季<br><br>出版社：人民邮电出版社</td></tr><tr><td>深度学习实践</td><td>深入浅出PyTorch</td><td><a href="https://github.com/datawhalechina/thorough-pytorch">文字教程</a> / <a href="https://www.bilibili.com/video/BV1L44y1472Z">视频教程</a></td></tr><tr><td>必修</td><td>推荐系统基础</td><td>有趣的推荐算法</td><td><a href="https://github.com/datawhalechina/fun-rec">文字教程</a></td></tr><tr><td rowspan="3">选修</td><td>强化学习基础</td><td>强化学习教程</td><td><a href="https://github.com/datawhalechina/easy-rl">文字教程</a><br><br>配套教材：《Easy RL：强化学习教程》<br><br>作者：王琦、杨毅远、江季<br><br>出版社：人民邮电出版社</td></tr><tr><td>SQL基础</td><td>奇妙的SQL</td><td><a href="https://github.com/datawhalechina/wonderful-sql">文字教程</a></td></tr><tr><td>大数据开发基础</td><td>妙趣横生大数据</td><td><a href="https://github.com/datawhalechina/juicy-bigdata">文字教程</a></td></tr><tr><td rowspan="2">实践</td><td>新闻推荐</td><td>零基础入门推荐系统 - 新闻推荐</td><td><a href="https://github.com/datawhalechina/fun-rec/tree/master/NewsRecommendation">教程地址</a></td></tr><tr><td>其他</td><td>数据竞赛Baseline & Topline分享</td><td><a href="https://github.com/datawhalechina/competition-baseline">教程地址</a></td></tr></tbody></table>

## 📷 计算机视觉（Computer Vision，CV）

💡

故事汇 🍿

《计算机视觉算法工程师的一天》

作者：华泽

小图，一名工作经验两年半的CV算法工程师，其每天的工作内容如下：

数据标注：首先是检查标注组新标注出的数据质量和数量，进行验收和指导，剔除掉不合格的标注，如果需求有变动则会重新沟通确定后续的标注数据类型、数据源等。若是非常简单的数据标注，小图通常会写Python脚本来跑一些预训练模型、调调参数推理一遍数据，也能标注出符合要求的数据。

读论文：处理完数据，小图通常会花一些时间阅读最新的论文，CV领域进展迅速，每天都会不断涌现出新的方法和技术，比如目标检测领域最近又又又新出了YOLOv7、YOLOv8，还有相关的pro、max、plus等变体版本，简单翻了翻，有结合了 **Transformer** 的，有结合了 **Diffusion** 的图像生成算法的，有使用多模态、大模型技术做的，偶尔还会出现一些从NLP领域借鉴的思路，先全部加入到待办事项列表中，之后有空了再详细看看，写一篇笔记，在部门组会上分享。

需求评审：客户和商务团队的成员经常会提出新的功能和需求，因此需要小图和架构师、产品等开会讨论，哪些些可以做， 哪些做不了，哪些做起来很费事费时等，最后确定一下需求优先级，商量如何进行合理地排班。

写代码：小图看了一眼bug面板和需求排班面板，需要他处理的工作如下：

1. “部分摄像头视角的画面存在鱼眼畸变，需要新增正畸处理”——使用
	OpenCV
	库结合
	NumPy
	的一些操作，跑了一批数据，调整下参数，效果很好，直接整理代码开始提测；
2. “客户反馈识别不准，漏检严重”—— 仔细一看是原来是一个祖宗级别的端侧项目，用的是TensorFlow1+机器学习算法+OpenCV来识别高空抛物的算法项目，代码一查有上千行了，这就有点棘手了，需要找同事、架构师和产品一起拉个会讨论讨论是重构还是接着填坑；
3. “内存泄露，服务器每天都要重启一次” —— 出问题的项目采用的技术方案是PyTorch转TensorRT + C++的GPU推理侧部署，内存泄漏的可疑点有很多，需要深入排查；
4. “新需求评审会 下午xxx”；
5. ...

模型训练：作为公司年度十佳员工的小图，一想到显卡集群里面的A100显卡晚上下班后就会闲着，他就睡不着觉，于是赶在下班前给模型训练代码加一下 **PyTorch** 的多机多卡并行训练、混合精度训练，以提升显卡的利用率和模型训练速度，确保第二天就能看到新模型的效果。

### 🗒 课程表

<table><tbody><tr><td>课程性质</td><td>课程类型</td><td>课程名</td><td>课程资料</td></tr><tr><td rowspan="6">基础</td><td>Python基础</td><td>聪明办法学Python</td><td><a href="https://github.com/datawhalechina/learn-python-the-smart-way-v2">文字教程</a> / <a href="https://www.bilibili.com/video/BV1x44y1w76d">视频教程</a></td></tr><tr><td>NumPy基础</td><td>巨硬的NumPy</td><td><a href="https://github.com/datawhalechina/powerful-numpy">文字教程</a></td></tr><tr><td>机器学习理论</td><td>吃瓜教程</td><td><a href="https://www.datawhale.cn/learn/summary/2">文字教程</a> / <a href="https://www.bilibili.com/video/BV1Mh411e7VU">视频教程</a><br><br>配套教材：《机器学习公式详解（第2版）》<br><br>作者：谢文睿、秦州、贾彬彬<br><br>出版社：人民邮电出版社</td></tr><tr><td>机器学习实践</td><td>西瓜书代码实战</td><td><a href="https://github.com/datawhalechina/machine-learning-toy-code">文字教程</a> / <a href="http://www.bilibili.com/video/BV1r3pieDE42">视频教程</a></td></tr><tr><td>深度学习理论</td><td>李宏毅深度学习教程</td><td><a href="https://github.com/datawhalechina/leedl-tutorial">文字教程</a><br><br>配套教材：《深度学习详解》<br><br>作者：王琦、杨毅远、江季<br><br>出版社：人民邮电出版社</td></tr><tr><td>深度学习实践</td><td>深入浅出PyTorch</td><td><a href="https://github.com/datawhalechina/thorough-pytorch">文字教程</a> / <a href="https://www.bilibili.com/video/BV1L44y1472Z">视频教程</a></td></tr><tr><td rowspan="3">必修</td><td rowspan="2">图像处理基础</td><td>OpenCV</td><td><a href="https://github.com/datawhalechina/team-learning-cv/tree/master/ImageProcessingFundamentals">文字教程</a></td></tr><tr><td>动手学CV</td><td><a href="https://github.com/datawhalechina/dive-into-cv-pytorch">文字教程</a></td></tr><tr><td>图像生成基础</td><td>Stable Diffusion教程</td><td><a href="https://github.com/datawhalechina/hugging-sd">文字教程</a></td></tr><tr><td rowspan="3">实践</td><td>语义分割</td><td>零基础入门语义分割-地表建筑物识别</td><td><a href="https://github.com/datawhalechina/team-learning-cv/tree/master/AerialImageSegmentation">教程地址</a></td></tr><tr><td>OCR</td><td>零基础入门CV - 街景字符编码识别</td><td><a href="https://github.com/datawhalechina/team-learning-cv/tree/master/CharacterCodingRecognition">教程地址</a></td></tr><tr><td>其他</td><td>数据竞赛Baseline & Topline分享</td><td><a href="https://github.com/datawhalechina/competition-baseline">教程地址</a></td></tr></tbody></table>

## 📊 大数据开发（Big Data Develop）

💡

故事汇 🍿

《大数据开发工程师的一天》

作者：王嘉鹏

小鹏，一名工作经验两年半的大数据开发工程师。每天的上午是一天中最重要的日子，对于小鹏也是这样。由于运营同学有一个重要报表数据在昨天完成了上线，今天需要确保运营上午上班后能根据有效数据来做策略。早上6点，小鹏便被报警电话叫醒，打开了电脑查看原因，发现workflow工作流提示在数据查询时写ads表时出错了。

于是小鹏马上估算了下解决问题的时间，确保 8点前可以修复并产出数据时，他开始了修复。首先，他检查经过ETL产出数据是否和期望数据一致。确保一致后，接下来，他按照 **数仓建模** 的思路（ads->dm->dwm->dwd）倒序排查出错的原因，在排查到dwm时，发现是因为资源打满导致任务失败。

随后，他尝试着了改进 **Hive** 分区表，在上层建立二级分区的方式打散数据，以便能更有效的支持检索。同时，他进行了关键性能优化，分析了一个长时间运行的数据处理作业，尝试了调整数据分片和调整 **Spark** 作业的配置，从而更快的执行结果。同时他也分析了维度分布，使用提前预聚合的方法打散数据，方便之后的存储。

最终到了8点，ads表顺利写入，这就预示着9点时运营需要的数据能正常产出。小鹏长吐一口气，整理了下修改的思路文档，以便上午上班后和业务方同步下优化后的效率提升程度。

到了下午，又接了两个取数的需求，需要和看板数据做对比使用。小鹏分析了下需求，只需要比对数据，而无需再建立数仓，因此只需要和业务方对齐口径，写相应的 **SQL** 即可。

下午5点，小鹏给业务方交付了数据，检验通过。在业务方使用数据时，又提了一些边角料的需求，套用之前储备好的模板便快速搞定了，最终结束了一天的工作。

### 🗒 课程表

<table><tbody><tr><td>课程性质</td><td>课程类型</td><td>课程名</td><td>课程资料</td></tr><tr><td rowspan="4">基础</td><td>Python基础</td><td>聪明办法学Python</td><td><a href="https://github.com/datawhalechina/learn-python-the-smart-way-v2">文字教程</a> / <a href="https://www.bilibili.com/video/BV1x44y1w76d">视频教程</a></td></tr><tr><td>Java基础</td><td>韩顺平 零基础30天学会Java</td><td><a href="https://www.bilibili.com/video/BV1fh411y7R8">视频教程</a></td></tr><tr><td>SQL基础</td><td>奇妙的SQL</td><td><a href="https://github.com/datawhalechina/wonderful-sql">文字教程</a></td></tr><tr><td>Pandas基础</td><td>Pandas数据处理与分析</td><td><a href="https://github.com/datawhalechina/joyful-pandas">文字教程</a><br><br>配套教材：《pandas数据处理与分析》<br><br>作者：耿远昊<br><br>出版社：人民邮电出版社</td></tr><tr><td>必修</td><td>大数据开发基础</td><td>妙趣横生大数据</td><td><a href="https://github.com/datawhalechina/juicy-bigdata">文字教程</a></td></tr></tbody></table>

## 📈 数据分析（Data Analysis，DS）

💡

故事汇 🍿

小红，一名工作经验两年半的的数据分析师，每天的工作内容主要是围绕数据收集、分析和报告编写展开。早上来到公司后，小红便接到了来自业务方的需求，今天的需求是分析公司销售数据以判断市场趋势。跟业务方详细了解完数据需求和分析任务后，小红便开始进行数据收集，调用了公司内部的数据管理系统，编写相应 **SQL** 获取了所需的销售数据、用户行为数据和产品数据。

数据收集完成后，小红先是用 **Excel** 对数据进行了较为简单的初步整理和清洗，接着，小红进一步使用 **Python** 的 **Pandas** 进行更为复杂的数据预处理，如缺失值处理、异常值检测等。完成这些数据预处理工作后，小红便得到了可以进行分析的数据。

接下来是数据分析环节。依据业务方的需求，小红用 **Matplotlib** 进行数据可视化，制作了各类统计图表，如柱状图、折线图和散点图，直观地展示数据的分布和变化趋势。同时小红也使用了 **机器学习算法** 对数据进行回归和分类分析。

午餐后，小红开始编写数据分析报告。首先描述了数据收集和预处理的过程，然后详细解释了数据分析的结果，包括统计结果和图表。在报告的结论部分，小红总结了本次数据分析的主要发现，并提出了基于数据分析的建议。

报告编写完成后，小红将它发送给了业务方，并一起开会讨论了报告的内容，对部分数据进行了再次分析和解读，以确保数据分析结论的准确性。

下午的时候，小红进行了一些例行的数据更新和维护工作，保证公司的数据系统能正常运行。同时还对一些新的数据分析工具和技术进行了学习和研究，以提升自己的数据分析能力。

总的来说，通过数据分析，小红帮助公司理解了业务现状和趋势，为决策提供了有价值的信息。

### 🗒 课程表

<table><tbody><tr><td>课程性质</td><td>课程类型</td><td>课程名</td><td>课程资料</td></tr><tr><td rowspan="7">基础</td><td>Python基础</td><td>聪明办法学Python</td><td><a href="https://github.com/datawhalechina/learn-python-the-smart-way-v2">文字教程</a> / <a href="https://www.bilibili.com/video/BV1x44y1w76d">视频教程</a></td></tr><tr><td>SQL基础</td><td>奇妙的SQL</td><td><a href="https://github.com/datawhalechina/wonderful-sql">文字教程</a></td></tr><tr><td>Excel基础</td><td>自由Excel</td><td><a href="https://github.com/datawhalechina/free-excel">文字教程</a> / <a href="https://www.bilibili.com/video/BV1r64y1h75T">视频教程</a></td></tr><tr><td>Pandas基础</td><td>Pandas数据处理与分析</td><td><a href="https://github.com/datawhalechina/joyful-pandas">文字教程</a><br><br>配套教材：《pandas数据处理与分析》<br><br>作者：耿远昊<br><br>出版社：人民邮电出版社</td></tr><tr><td>NumPy基础</td><td>巨硬的NumPy</td><td><a href="https://github.com/datawhalechina/powerful-numpy">文字教程</a></td></tr><tr><td>机器学习理论</td><td>吃瓜教程</td><td><a href="https://www.datawhale.cn/learn/summary/2">文字教程</a> / <a href="https://www.bilibili.com/video/BV1Mh411e7VU">视频教程</a><br><br>配套教材：《机器学习公式详解（第2版）》<br><br>作者：谢文睿、秦州、贾彬彬<br><br>出版社：人民邮电出版社</td></tr><tr><td>机器学习实践</td><td>西瓜书代码实战</td><td><a href="https://github.com/datawhalechina/machine-learning-toy-code">文字教程</a> / <a href="http://www.bilibili.com/video/BV1r3pieDE42">视频教程</a></td></tr><tr><td>必修</td><td>数据分析基础</td><td>动手学数据分析</td><td><a href="https://github.com/datawhalechina/hands-on-data-analysis">文字教程</a></td></tr><tr><td rowspan="2">选修</td><td rowspan="2">数据可视化</td><td>matplotlib奇遇记</td><td><a href="https://github.com/datawhalechina/fantastic-matplotlib">文字教程</a></td></tr><tr><td>极好的Plotly</td><td><a href="https://github.com/datawhalechina/wow-plotly">文字教程</a> / <a href="https://www.bilibili.com/video/BV1Df4y1A7aR">视频教程</a></td></tr><tr><td rowspan="5">实践</td><td rowspan="2">分类</td><td>零基础入门金融风控-贷款违约预测</td><td><a href="https://github.com/datawhalechina/team-learning-data-mining/tree/master/FinancialRiskControl">教程地址</a></td></tr><tr><td>零基础入门数据挖掘-心跳信号分类预测</td><td><a href="https://github.com/datawhalechina/team-learning-data-mining/tree/master/HeartbeatClassification">教程地址</a></td></tr><tr><td>回归</td><td>零基础入门数据挖掘之二手车交易价格预测</td><td><a href="https://github.com/datawhalechina/team-learning-data-mining/tree/master/SecondHandCarPriceForecast">教程地址</a></td></tr><tr><td>综合</td><td>零基础入门数据分析之学术前沿趋势分析</td><td><a href="https://github.com/datawhalechina/team-learning-data-mining/tree/master/AcademicTrends">教程地址</a></td></tr><tr><td>其他</td><td>数据竞赛Baseline & Topline分享</td><td><a href="https://github.com/datawhalechina/competition-baseline">教程地址</a></td></tr></tbody></table>

## 💐 致敬课程背后可爱的贡献者们

💡

谢谢你们！

薛传雨、王复振、杨煜、闫钟峰、杨梦迪、苏鹏、徐旺华、张晋、汪健麟、杨佳达、耿远昊、郝少春、谢文睿、秦州、贾彬彬、居凤霞、马晶敏、周天烁、叶梁、胡风范、陈安东、金娟娟、老表、李玲、高立业、张文涛、李祖贤、六一、陈琰钰、杨剑砺、李运佳、皮钱超、詹好、王茂霖、李一飞、杨昱文、刘羽中、王贺、刘洋、王佳旭、金一鸣、李嘉骐、牛志康、罗如意、吴忠强、何世福、徐何军、李万业、陈锴、梁家晖、宁彦吉、田雨、赖敏材、汪志鸿、王辰玥、唐鑫、宋禹成、王琦、杨毅远、江季、陈信达、安晟、闫永强、宋志龙、沈豪、袁明坤、王程伟、张强、游璐颖、樊亮、杨皓博、康兵兵、刘太路、芙蕖、聂平、张帆、张贤、李泺秋、蔡杰、hlzhang、台运鹏、张红旭、陈海顺、聂雄伟、杰少、王鹏、骆秀韬、王洲烽、蒋志政、王嘉鹏、伊小雪、胡锐锋、长琴、黄玉琳、易华挥、邹雨衡、宋志学、徐虎、刘伟鸿、Joye、魂兮、宋志学、韩颐堃、陈逸涵、仲泰、万礼行、小饭同学、诸世纪、Zhang Yixin、Sarai

课程分类：github开源教程

课程难度：初级

推荐人/创作人：未命名用户

热度：7015人已学习，1人已评价

留下评价

您的每一条课程评价，都是在为后来的学习者指点迷津。

### 热门课程

- ![课程封面图](https://datawhale-business.oss-cn-hangzhou.aliyuncs.com/dashboard/1762174693820/db775abd897a0b591ae5265bd5b9f155.png)
	Hello-Agents：从零开始构建智能体系统原理与实践教程
	近期2232人参与
- ![课程封面图](https://assets.datawhale.cn/3442/dashboard/1775630679632/%E5%B0%81%E9%9D%A2.jpg)
	《Agent设计模式》共学营
	近期2113人参与
- ![课程封面图](https://datawhale-business.oss-cn-hangzhou.aliyuncs.com/dashboard/1758099085219/blob)
	动手学Agent应用开发
	近期1215人参与
- ![课程封面图](https://datawhale-business.oss-cn-hangzhou.aliyuncs.com/3659/dashboard/1734000354979/%E5%87%A1%E5%B0%94%E8%B5%9B%E6%96%87%E5%AD%A6%E8%B6%A3%E5%91%B3%E5%85%AC%E4%BC%97%E5%8F%B7%E9%A6%96%E5%9B%BE+%281%29.jpg)
	Datawhale人工智能培养方案
	近期1093人参与