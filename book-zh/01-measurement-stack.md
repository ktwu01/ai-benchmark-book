<!-- book-nav-start -->
[← 上一章](00-preface.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/01-measurement-stack.md) · **简体中文** · [下一章 →](02-validity-and-decisions.md)
<!-- book-nav-end -->

# 第 1 章：AI Benchmark 的解剖结构（五层测量栈）

技术报告写*“模型 X 在 Benchmark Y 上取得了 74.2% 的成绩”*时，实际上把一套五层的实验装置压缩成了一个标量。模型权重完全不变时，只改动其中任意一层，报告的分数就可能变化 **5 到 35 个百分点**。这一变化幅度远大于前沿模型相邻版本之间常见的 1.5 个百分点差距。

## 五层测量栈（The Five-Layer Measurement Stack）

1. **任务分布（Task Distribution，$D$）：** 题目总体、难度分布、各领域的抽样比例，以及数据集划分规则（静态文件、程序化变体生成器、截止日期后滚动采集的样本，或线上真实生产轨迹）。
2. **提示词与脚手架（Prompt & Scaffold，$S$）：** 系统指令、少样本示例（few-shot exemplars）、思维链或扩展思考预算（extended-thinking budget）、工具调用 Schema、子智能体路由策略、重试机制与上下文压缩循环。
3. **执行外壳（Execution Harness，$H$）：** 解码超参数（温度、top-$p$、最大生成 token 数）、容器镜像、依赖锁文件（lockfiles）、挂钟时间/步数超时阈值、停止信号的语义，以及答案提取解析器。
4. **验证器或裁判（Verifier or Judge，$V$）：** 精确字符串归一化器、可执行单元测试套件、形式化内核检查器（如 Lean 4）、成对竞技场投票，或基于评分细则的 `LLM-as-a-Judge`。
5. **聚合指标（Aggregation Metric，$M$）：** 跨领域微平均（micro-average）与宏平均（macro-average）、单次采样 `pass@1`、多数投票（`cons@64`）、全部通过的可靠性指标 `pass^k`、Brier 分数、Elo 等级分，或按美元成本/延迟归一化后的准确率。

> **Benchmark 系统第一定律：** 分数不只取决于模型权重，不能写成单变量函数 $f(\text{Model})$。每一个公开发布的分数都是七元组 $f(\text{Model}, D, S, H, V, M, t)$ 的一次具体取值，其中 $t$ 记录评测的精确时间戳与语料库版本。

## 未锁定的评测协议导致榜单分数不可比

在 [Benchmark Radar](https://arxiv.org/abs/2609.11115) 审计的公开模型卡中，同一个 benchmark 名称背后常常是彼此不兼容的测量设置。如果研发团队直接针对未锁定协议的代理指标做定向优化（**benchmaxxing**），模型得到的往往只是在特定表面条件下的得分提升，底层能力没有相应提高：

| 协议漂移类型 | 已记录的前沿模型案例 | 典型分数变化幅度 |
|---|---|---:|
| 子集 / 版本漂移 | 全量 `SWE-bench`（2,294 题）对比 `Lite`（300 题）、`Verified`（500 题）或 `Pro`；又如 `AIME 2024` 对比 `2026` | 10–35 个百分点 |
| 执行外壳 / 脚手架漂移 | 同一组模型权重在 `Terminal-Bench` 上只更换执行外壳，分数从 **58% 升至 80%**（+22 个百分点，见 [Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)） | 8–25 个百分点 |
| 推理算力预算漂移 | 最大思考 token 数为 4K 对比 163,840、是否允许使用 Python 解释器，或 `pass@1` 对比 `cons@64` | 5–20 个百分点 |
| 解析器 / 裁判漂移 | 严格的 `\boxed{}` 正则提取器对比宽松的 LLM 等价性裁判（或 `GPT-5.2` 裁判对比 `GPT-5.5` 裁判） | 2–8 个百分点 |

Big Bench Theory（[alphaXiv:2612.big-bench-theory](https://www.alphaxiv.org/abs/2612.big-bench-theory)）用 `Benchmark Radar v0.18.0` 的数据统计了这一问题的规模：

- 在 **1,238** 条带分数的目录记录中，只有 **15** 条（**1.2%**）通过全部 4 项基本可比性检查。
- **2,943** 条经整理的模型卡分数行覆盖 **157** 个 benchmark，按（测量工具，评测协议）分成 **1,079** 个分组。其中 **68.1%** 的分组只有一条记录，在相同协议下没有可比较的第二条记录。
- **8** 个接近满分的头条最高分，在固定评测协议下没有一个（0/8）有重复结果（见第 6 章）。

## 总体不变量与“沉默法则”（The Silence Rule）

大规模聚合评测元数据时，如果流水线把不同性质的实体混在一起，或对未经核验的实验设置直接取平均，聚合结果就会失真。Benchmark Radar（[arXiv:2609.11115](https://arxiv.org/abs/2609.11115)）在 `2026-12-20` 的实时语料库上执行两条结构性不变量：

1. **两个总体互斥，数量不相加：**
   - **总体 A：每日发现语料库（Daily Discovery Corpus）。** 持续追踪 **42** 个公开数据源（18 个直连采集器 + 24 个一手研究与工程订阅源）中新发布或更新的论文、代码仓与数据集。系统只用精确标识符（DOI、Zenodo 概念 DOI、arXiv ID、OpenReview ID、GitHub `owner/repo`、Hugging Face `kind:owner/name`；不使用模糊标题匹配）做关联，把 **144** 个每日快照中的 **74,094** 条累计观测归并为 **38,904** 个去重发现实体。漏掉一个真实新 benchmark 的代价远高于多标记一条噪声，因此系统用优先级评分（`0–100`）决定是否显示推荐徽章，不直接删除记录。智能体相关标签采用经过校准的 15-token 邻近窗口规则：在 **75.0%** 的精确率下，召回率从 **21.7%** 提高到 **95.0%**；双标注员一致性为 $\kappa = 0.888$。
   - **总体 B：共享 Benchmark 目录（Shared Benchmark Catalog）。** 在 **8** 个目录源中，每个 `(source, source_benchmark_id)` 对应一条不可变的权威记录（共 **4,530** 条 benchmark 记录，包含来自 **113** 家机构的 **1,201** 个模型的 **15,961** 条带评测协议标签的有效分数行）。经人工复核的身份关联（**60** 组 `equivalent` 等价关系与 **10** 组 `variants` 变体关系）只用于跨页交叉引用，不合并记录，也不丢弃原始数据来源。

2. **沉默法则（数据来源优先于虚假精度）：** 数据源审计发现，不同聚合平台的数据质量差异很大。第三方独立评测机构 `Artificial Analysis` 在 **25** 项追踪指数上提供 **7,050** 条标准化实测结果（覆盖 **595** 个评分模型）；`OpenCompass Hub` 的 **461** 条记录中，**96%** 附有论文链接，**92%** 附有 GitHub 代码仓链接。相比之下，系统抓取 `LLM Stats`（**687** 个 benchmark、**5,544** 条分数）后发现：论文或代码仓链接率为 **0%**；100% 的记录标记为 `verified=False`；**97.6%**（`5,410/5,544`）为厂商自报分数；另有 5 条分数超过声明的满分 `max_score`（例如 `vending-bench-2` 在 `max_score=1.0` 下填报 `8017.59`）。按照**沉默法则**，所有分数都按汇报来源和精确的协议字符串分列展示。不同协议的分数不求平均；缺失字段显式记为“未知”（unknown），不做插补。

## 保存逐题响应矩阵（Item-Level Response Matrix）

如果只保存一个标量均值，逐题的协方差结构就会丢失，而统计排障、配对显著性检验和心理测量建模都需要这一结构。斯坦福 AIMS 的**测量数据银行**（**Measurement Data Bank**）已收录 **270** 个 benchmark、约 **840 万**道题目和 **9,210 万**条逐题响应（参见 [Why AI Benchmarks Are Broken](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/)）。参照这一做法，评测流水线应完整保存**响应矩阵** $R \in \{0, 1, \text{NA}\}^{S \times I}$：

- **以完整的系统配置作为行主键：** `{model, version, harness, reasoning_effort, toolset, access_date}` 中任意一项变化时，新建一行记录。判分器或评分细则变化时，分配新的题目 ID。
- **未观测的单元格记为 `NA`，不记为 `0`：** 运行超时、执行外壳崩溃和未评测的子集划分，各自保留独立的结构化状态码。不能缩小分母，也不能把未观测的任务按零分处理。
- **在趋势图中标出协议断点：** 两个历史数据点在 `(instrument, split, scaffold, budget, verifier)` 上只要有任何差异，图表就应显示协议断点，不能用一条连续的趋势线把它们连起来。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。我们尽量做到，每条信息都附有公开来源，可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。
