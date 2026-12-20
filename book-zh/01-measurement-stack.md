<!-- book-nav-start -->
[← 上一章](00-preface.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/01-measurement-stack.md) · **简体中文** · [下一章 →](02-validity-and-decisions.md)
<!-- book-nav-end -->

# 第 1 章：AI Benchmark 的解剖结构（五层测量栈）

当一份技术报告宣称*“模型 X 在 Benchmark Y 上取得了 74.2% 的成绩”*时，它实际上把一套由五个层级组成的实验装置压缩成了一个孤立的标量。在完全冻结模型权重的前提下，只需改动其中任何一个层级，汇报出的分数往往就会剧烈摆动 **5 到 35 个百分点**——足以彻底淹没前沿模型迭代之间常见的 1.5 个百分点差距。

## 五层测量栈（The Five-Layer Measurement Stack）

1. **任务分布（Task Distribution，$D$）：** 题目总体、难度曲率、领域抽样比例以及数据集划分纪律（静态文件、程序化变体生成器、截止日期后滚动采集样本，或线上真实生产轨迹）。
2. **提示词与脚手架（Prompt & Scaffold，$S$）：** 系统指令、少样本示例（few-shot exemplars）、思维链或扩展思考预算（extended-thinking budget）、工具调用 Schema、子智能体路由策略、重试机制与上下文压缩循环。
3. **执行外壳（Execution Harness，$H$）：** 解码超参数（温度、top-$p$、最大生成 token 数）、容器镜像、依赖锁文件（lockfiles）、挂钟时间/步数超时阈值、停止信号语义以及答案提取解析器。
4. **验证器或裁判（Verifier or Judge，$V$）：** 精确字符串归一化器、可执行单元测试套件、形式化内核检查器（如 Lean 4）、成对竞技场投票器，或基于评分细则的 `LLM-as-a-Judge`。
5. **聚合指标（Aggregation Metric，$M$）：** 跨领域微平均（micro-average）与宏平均（macro-average）、单次采样 `pass@1` 与多数投票（`cons@64`）及全通可靠性 `pass^k`、Brier 分数、Elo 等级分，或经美元成本/延迟归一化后的准确率。

> **Benchmark 系统第一定律：** 任何分数都绝不是模型权重的单变量属性 $f(\text{Model})$。每一个公开发布的读数，都是七元组 $f(\text{Model}, D, S, H, V, M, t)$ 的一次具体实现，其中 $t$ 记录了精确的评测时间戳与语料库修订版本。

## 未锁定的评测协议如何悄无声息地腐蚀榜单

在 [Benchmark Radar](https://arxiv.org/abs/2609.11115) 审计的公开模型卡中，完全相同的 benchmark 名称背后常常隐藏着彼此互不兼容的测量仪器。一旦研发团队针对未锁定协议的代理指标直接开展定向刷榜优化（**benchmaxxing**），模型习得的往往只是脆弱的表面条件反射，而非真正底层能力：

| 协议漂移模式 | 已记录的前沿失效案例 | 典型分数摆幅 |
|---|---|---:|
| **子集 / 版本漂移** | 全量 `SWE-bench`（2,294 题）对比 `Lite`（300 题）、`Verified`（500 题）或 `Pro`；又如 `AIME 2024` 对比 `2026` | 10–35 个百分点 |
| **执行外壳 / 脚手架漂移** | 同一组模型权重在 `Terminal-Bench` 上仅凭更换执行外壳，分数便从 **58% 跃升至 80%**（+22 个百分点，见 [Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)） | 8–25 个百分点 |
| **推理算力预算漂移** | 4K 对比 163,840 最大思考 token 数、是否开放 Python 解释器权限，或 `pass@1` 对比 `cons@64` | 5–20 个百分点 |
| **解析器 / 裁判漂移** | 严格的 `\boxed{}` 正则提取器对比宽松的 LLM 等价性裁判（或 `GPT-5.2` 对比 `GPT-5.5` 裁判版本） | 2–8 个百分点 |

## 总体不变量与“沉默法则”（The Silence Rule）

大规模聚合评测元数据时，只要流水线把不同性质的实体混为一谈，或对未经核验的实验设置强行取平均，整个聚合体系就会失真。Benchmark Radar（[arXiv:2609.11115](https://arxiv.org/abs/2609.11115)）在其 `2026-12-20` 实时语料库上强制执行两条结构性不变量：

1. **严格互斥、绝不相加的两大总体：**
   - **总体 A —— 每日发现语料库（Daily Discovery Corpus）：** 持续追踪 **42** 个公开数据源（18 个直连采集器 + 24 个一手研究与工程订阅源）中新发布或更新的论文、代码仓与数据集，仅凭精确标识符（DOI、Zenodo 概念 DOI、arXiv ID、OpenReview ID、GitHub `owner/repo`、Hugging Face `kind:owner/name`——绝不使用模糊标题匹配）将 **144** 个每日快照中的 **74,094** 条累计观测关联归并为 **38,904** 个去重发现实体。由于漏掉一个真实新 benchmark 的代价远高于多标记一条噪声，系统用优先级评分（`0–100`）驱动推荐徽章而非直接删库；同时，智能体相关标签采用经校准的 15-token 邻近窗口规则（在 **75.0%** 精确率下将召回率从 **21.7%** 大幅提升至 **95.0%**；双标注员一致性达 $\kappa = 0.888$）。
   - **总体 B —— 共享 Benchmark 目录（Shared Benchmark Catalog）：** 跨 **8** 个目录源按 `(source, source_benchmark_id)` 维护不可变的单条权威记录（共 **4,530** 条 benchmark 记录；涵盖来自 **113** 家机构的 **1,201** 个模型上的 **15,961** 条带评测协议标签的有效分数行）。经人工复核的身份关联（**60** 组 `equivalent` 等价关系与 **10** 组 `variants` 变体关系）仅做跨页交叉引用，绝不折叠抹去原始数据溯源。

2. **沉默法则（溯源优先于虚假精度）：** 数据源审计揭示了不同聚合平台之间悬殊的质量落差。第三方独立评测机构 `Artificial Analysis` 在 **25** 项追踪指数上提供了 **7,050** 条标准化实测结果（覆盖 **595** 个评分模型）；`OpenCompass Hub` 的 **461** 条记录中有 **96%** 附有论文链接、**92%** 附有 GitHub 代码仓链接。反观对 `LLM Stats`（**687** 个 benchmark、**5,544** 条分数）的系统抓取审计：其论文或代码仓链接率为 **0%**，100% 的记录标记为 `verified=False`，高达 **97.6%**（`5,410/5,544`）为厂商自报分数，甚至出现了 5 条超过预设满分 `max_score` 的荒谬数值（例如 `vending-bench-2` 在 `max_score=1.0` 下赫然填报 `8017.59`）。依据**沉默法则**，所有分数必须按汇报来源与精确协议字符串严格分列展示——绝不跨不兼容协议求平均，缺失字段必须显式保持为“未知”（unknown），严禁臆测插补。

## 持久化存储逐题响应矩阵（Item-Level Response Matrix）

把评测结果压缩成一个标量均值，会彻底销毁统计排障、配对显著性检验与心理测量建模所必需的逐题协方差结构。借鉴斯坦福 AIMS 的**测量数据银行**（**Measurement Data Bank**，已汇聚 **270** 个 benchmark、约 **840 万**道题目与 **9,210 万**条逐题响应；参见 [Why AI Benchmarks Are Broken](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/)），现代评测流水线必须完整持久化**响应矩阵** $R \in \{0, 1, \text{NA}\}^{S \times I}$：

- **以完整系统配置作为行主键：** 只要 `{model, version, harness, reasoning_effort, toolset, access_date}` 中任意一项发生变动，就必须新建一行记录；只要判分器或评分细则发生变更，就必须分配全新的题目 ID。
- **未观测单元格记为 `NA`，绝不填 `0`：** 运行超时、执行外壳崩溃以及未评测的子集划分，必须保留各自独立的结构化状态码，严禁悄然缩小分母或把未观测任务当成零分填充。
- **在趋势图中显式绘制协议断点：** 只要两个历史数据点在 `(instrument, split, scaffold, budget, verifier)` 上存在任何差异，图表就必须渲染不连续的协议断点，而不能用一条看似平滑的趋势线将它们强行串联。
