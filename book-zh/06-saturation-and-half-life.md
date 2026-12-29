<!-- book-nav-start -->
[← 上一章](05-stochasticity-and-cost.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/06-saturation-and-half-life.md) · **简体中文** · [下一章 →](07-contamination-and-leakage.md)
<!-- book-nav-end -->

# 第 6 章：饱和、剩余空间与 Benchmark 半衰期

静态 AI benchmark 作为测量工具，有效使用期很短。**Benchmarks' Last Exam**（`arXiv:2611.27622`，Zhu & Cat, 2026；`benchmarks-last-exam.com`）追踪了 2020 年 9 月至 2026 年 11 月间 86 个主流百分制 benchmark，Aaron Shen 的调查报道（[Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)）介绍了这项研究。研究发现，**静态 benchmark 的中位半衰期缩短了 75%，从 2020 年代初的 15.0 个月降至 2026 年的 3.8 个月**。benchmark 的中位有效寿命也从 2025 年的 9.7 个月缩短到 2026 年的 8.2 个月。早期常用的 benchmark 寿命较长：`MATH` 为 38.3 个月，`MMLU` 为 25.4 个月，`SWE-bench Verified` 为 18 个月，`GPQA Diamond` 为 12.5 个月；`AIME 2025` 只有 2.1 个月。组织专家设计、修订并验证一套 benchmark 通常需要 6 到 12 个月，因此静态测试集失效的速度已经快于专家构建它们的速度。另外，Akhtar、Reuel 等人（ICML 2026，*When AI Benchmarks Plateau*，`arXiv:2602.16763`）独立评估了 60 个常用的 LLM benchmark，发现其中 **29 个（48.3%）** 处于高度或极度饱和状态。

## 经缺陷修正的有效上限与指数衰减半衰期

实际的 benchmark 很少到 100.0% 才饱和。当比例为 $d$ 的题目存在标准答案错误、规约歧义或单元测试损坏时，该测试集的**有效上限（Effective Ceiling）**降为 $C_{\text{eff}} = 1 - d$（可通过 `python3 calculations/calc.py defect-ceiling --defect-rate 0.15 --observed 0.75` 复现）。大规模人工编写的测试集通常含有约 15% 的措辞歧义和标注噪声，因此 *Benchmarks' Last Exam* 把工程实践中的饱和阈值设为 **75%**：模型得分超过 75% 后，剩余的真实能力差距落在题目缺陷与抽样噪声的范围内（$<3\text{ pp}$）。

| 经审计的题目缺陷率（$d$） | 观测模型得分 | 有效上限（$C_{\text{eff}}$） | 剩余空间（Headroom） | 缺陷率来源 |
|---:|---:|---:|---:|---|
| 15% | 75% | **85%** | **10 个百分点** | 大规模人工出题测试集的典型标注噪声水平 |
| 30% | 65% | **70%** | **5 个百分点** | `SWE-bench Pro`（2026 年 7 月审计发现约 30% 的任务存在缺陷） |
| 46% | 50% | **54%** | **4 个百分点** | Epoch AI 对 `HLE` 抽查 48 道题的审计（22/48 = 46% 存在问题） |

记时刻 $t$ 的剩余提升空间为 $H(t) = C - s(t)$。假设剩余空间按指数衰减 $H(t) = H(t_0)e^{-\lambda t}$，**benchmark 半衰期** $t_{1/2} = \frac{\ln 2}{\lambda}$ 表示初始剩余空间减少 50% 所需的月数（可通过 `python3 calculations/calc.py halflife --s0 40 --s1 85 --ceiling 100 --months 12` 复现）：

| benchmark 类型 | 12 个月内的分数变化（$C=100\%$） | 已缩小的剩余空间比例 | 半衰期（$t_{1/2}$） |
|---|---|---:|---:|
| 快速饱和（L1–L2 静态考试题） | 40% → 85% | 75.0% | **6.0 个月** |
| 中速变化的应用代码仓 benchmark（L3） | 20% → 60% | 50.0% | **12.0 个月** |
| 开放式 / 复杂交互环境工作流（L5–L8） | 10% → 28% | 20.0% | **37.3 个月** |

## 协议漂移导致的表观饱和：Benchmark Radar `v0.16.0` 饱和度审计

社交媒体上许多“某 benchmark 已被攻克”的头条，来自把互不兼容的评测协议画在同一坐标轴上得到的统计假象。**Benchmark Radar `v0.16.0` 协议感知饱和度审计**（`ktwu01/benchmark-half-life-paper`）检查了 **8** 个公开最高分与 100% 相差 $\le 5$ 分的 benchmark，逐一核对该最高分是否属于某个在 $\ge 2$ 个不同日期上重复出现的相同 `(test_version, evaluation_protocol)`（测试版本，评测协议）分层：

| Benchmark | 原始最高分 | 原始剩余空间 | 同协议重复观测下的剩余空间（$\ge 2$ 个日期） | 审计结论与说明 |
|---|---:|---:|---:|---|
| `AIME` | 99.2 | 0.8 分 | **20.2 分**（最高 79.8） | 建议替换（Replace）。99.2 分来自只出现过一次的特定协议（163,840-token + `GPT-5.5` 裁判） |
| `Arena-Hard` | 95.6 | 4.4 分 | **7.7 分**（最高 92.3） | 建议替换（Replace）。95.6 分对应的思考模式设置只在一个日期出现过 |
| `SWE-bench Verified` | 96.0 | 4.0 分 | **19.4 分**（最高 80.6） | 建议替换（Replace）。96.0 分使用的是只出现过一次的协议（5 次试验、自适应思考、最大努力度） |
| `HMMT` | 97.3 | 2.7 分 | **4.8 分**（单一机构） | 附条件采信（Qualify）。最高分协议只出现过一次；唯一跨日期重复的协议 `think max, pass@1` 只来自同一家机构 |
| `DeepSearchQA` | 95.0 | 5.0 分 | *无*（仅 1 个日期） | 附条件采信（Qualify）。`F1, reasoning=max` 协议没有在其他日期复现 |
| `MATH-500` | 98.0 | 2.0 分 | *无*（仅 1 个日期） | 附条件采信（Qualify）。没有任何精确协议分层覆盖两个日期 |
| `MathVision` | 97.8 | 2.2 分 | *无*（仅 1 个日期） | 附条件采信（Qualify）。`reasoning=max, with Python` 协议只出现在一个日期 |
| `tau2-bench` | 99.3 | 0.7 分 | *无*（仅 1 个日期） | 附条件采信（Qualify）。`Thinking (High), Telecom` 子集协议只出现在一个日期 |

审计结果显示：**8 个接近满分的最高分记录中，没有一个（0/8）在相同测试版本和评测协议下有跨日期复现**。在有跨日期同协议序列的四个 benchmark 中，有三个（`AIME`、`Arena-Hard`、`SWE-bench Verified`）在固定协议后的剩余空间仍为 **7.7 至 20.2 分**。

Big Bench Theory（[alphaXiv:2612.big-bench-theory](https://www.alphaxiv.org/abs/2612.big-bench-theory)）在 `Benchmark Radar v0.18.0` 上扩大了统计范围：

- 在带有已验证百分制分数的目录记录中，**47.6%** 的最高分达到 75% 或以上。
- 按发布年份统计，2024 年发布的 benchmark 有 **82.4%** 已饱和，2026 年发布的为 **12.5%**。
- 关注度高度集中：GitHub 星标的 Gini 系数为 **0.960–0.985**，前 1% 的 benchmark 获得 **63.8%–73.6%** 的星标。

各实验室报告的 benchmark 重合很少。Benchmark Radar 论文（[arXiv:2609.11115v6](https://arxiv.org/abs/2609.11115)，第 4.2 节）统计了开发者报告中的 benchmark 引用：在被引用的 **370** 个 benchmark 中，**227** 个（**61%**）只出现在一家实验室的报告里，其中 **160** 个只出现在一份报告中。报告次数多不等于被多家实验室采用：`OSWorld` 出现在 7 家实验室的 42 份报告中，`AIME` 出现在 14 家实验室的 30 份报告中。

## 生存分析建模与延长 benchmark 寿命的方法

1. **用生存分析（Survival Analysis）建模半衰期：** 如果只对已经饱和的 benchmark 做简单曲线拟合并计算平均半衰期，会引入幸存者偏差（survivorship bias）。应把“剩余空间缩小一半”定义为时间—事件终点（time-to-event outcome），按 BFE 能力档位分组，用 **Kaplan–Meier** 估计量估计生存曲线，并用 **Cox 比例风险回归（Cox proportional hazards）** 控制打榜尝试频次、学科领域和发布年份。尚未饱和的 benchmark 以最近一次有日期的读数作为**右删失（right-censored）**样本，保留在风险集中。
2. **通过结构设计延长测量窗口：** 把静态提示词改得更难、更晦涩，通常只能多维持 2–4 个月。能长期使用的设计包括：有状态交互环境（L3–L5）、没有上限的连续加速比或收益指标（如 `SWE-fficiency`）、基于对手相对水平变化的动态 Elo 对局（如 `CodeClash`）、按真实时间滚动更新且答案尚未揭晓的截止线（L9–L12），以及通过语义化小版本迭代持续删除错题和缺陷的软件式维护机制。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。我们尽量做到，每条信息都附有公开来源，可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。
