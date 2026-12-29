<!-- book-nav-start -->
[← 上一章](09-agentic-harnesses.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/10-authoring-and-economics.md) · **简体中文** · [下一章 →](11-production-flywheels.md)
<!-- book-nav-end -->

# 第 10 章：前沿任务构建与“大 Bench”经济学

大多数评测文献把 benchmark 当作可以从 Hugging Face 直接下载的外生数据集。在前沿工程实践中，一道精心构建、可严格验证的前沿任务所提供的诊断信息和商业价值，超过一万道合成小测题。评测工程师需要理解两件事：如何从真实运行轨迹中提炼前沿任务；数十亿美元规模的数据投入如何改变公开排行榜。

## 从业者四步法：找 → 切 → 造环境 → 跑与看轨迹

凭空构思的合成提示词很难难住前沿 Agent。`95%` 的纯 AI 合成日常 benchmark 发布后社区采用率为零（[Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)）。James Zhu 的实践手册（[A Survival Guide for the Big Bench Era](https://benchmark-radar.org/blog/big-bench-survival-guide/)）从日常 `Claude Code` 与 `Codex` 失败日志中提炼 Terminal-Bench 级别的任务，流程分为“**找 → 切 → 造环境 → 跑与看轨迹**”四步：

1. 找（挖掘高返工会话）：按四项条件筛选本地 Agent 会话记录。*(a)* 用户明确表示不满，之后有大规模人工返工 diff。*(b)* 包含多轮工具交互。*(c)* 能定位到一个错误决策，且只用犯错前的上下文就可以避免该错误。如果用户在十轮之后才补充隐性偏好，Agent 没有猜中这类偏好不应扣分。*(d)* 输入边界没有歧义，验收标准可以测试。
2. 切（任务分解）：从错误决策发生前的状态开始，截取到缺陷产物交付为止。分解规则：如果复合工作流 $A = B \to C \to D$，且前沿模型在子阶段 $B$、$C$、$D$ 单独测试时仍会失败，*不要把 $A$ 打包成一道端到端通过率为零的大任务*（`0%` 通过率既不能提供诊断区分度，也不能提供 RL 梯度信号）。应先把 $B, C, D$ 作为独立任务发布。只有当模型能分别通过 $B, C, D$、串联后却失败时，才把 $A$ 升级为长程集成任务。
3. 造环境（构建密封沙箱与双向校验）：把切片前的代码仓和数据库状态固定在版本锁定的 Docker 镜像中，删除自然语言 `instruction.md` 中的解题提示。同时准备两样东西：确定性的 **100% 满分参考解（oracle）** 脚本，以及二值（`0/1`）或连续值（`0–100`）的**验证器（verifier）**。然后从两个方向校准验证器：检查假阴性（错误拒绝合法的替代解法）和假阳性（错误通过只修补局部的投机补丁）。
4. 跑与看轨迹（逐行阅读运行轨迹）：用干净的前沿模型运行试验，并逐行阅读每一条轨迹。只靠自动化验证器，无法发现能通过评分但很脆弱的解法（原文称为“打翻茶杯式”解法）。机器评分量表可能给一份脆弱、难以维护的输出打 `5/5`，人类领域专家会判定它只值 `3/5`。*Benchmark 工程的核心工作是阅读轨迹。*

## “大 Bench 理论”的产业经济学

随着基础模型预训练配方趋同，行业竞争的关键转向**由谁来定义问题和奖励环境**（“验证器定律”；Aaron Shen，[Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)）：

| 市场主体 | 商业模式与产业规模（2026） | 结构性问题 |
|---|---|---|
| 任务作者（稀缺） | `Terminal-Bench v4.1`（66 道题）与 `TB-Science`（101 道题）全球仅有 **~100+ 位外部贡献者**；**1** 道发布级专家任务成本为 **`$1,000–$2,000`**（单个公开套件耗资 `$200K–$500K+`，历时 ≥6 个月） | 人类专家产能不足（例如，清华 / 北大有能力原创 IMO 级新题的竞赛本科生 <200 人） |
| 前沿数据独角兽 | **Mercor**（D 轮融资 `$750M`，估值 **`$20B`**，27 个月内年化营收 `$1M → $3B`）；**Mechanize**（成立 1 年即与 Google DeepMind 签下 **`>$1.5B`** 合同）；头部实验室每家投入 `$1B–$2B/yr`，供应商毛利率 >50% | 公开 benchmark 成为私有 RL 环境销售的获客渠道；benchmark 半衰期降至 3.8 个月后，同一数据集多次授权的非独家模式取代了 3×–5× 价格的买断制 |
| 采购价格竞争 | 国内数据采购的价格竞争把专家单题稿酬从 `2,000–5,000 RMB` 压低到 **`200 RMB/item`** | 200 RMB 低价的后果：一线专家退出，买方只能以 1/7 的价格买到 70% 质量的数据 |
| 独立第三方评测机构 | `Artificial Analysis`、`LMArena`、`Vals AI`、`SuperCLUE`、`司南（Sinan）` 出售 `$100K+` 的盲测保留集合同（数据供应商的营收约为其 ~10×） | DXOMARK 困境：面临出售付费“代表性子集”或为赞助商定制垂类榜单的商业化压力 |

大多数公开 benchmark 没有成为可复用的测量工具。Big Bench Theory（[alphaXiv:2612.big-bench-theory](https://www.alphaxiv.org/abs/2612.big-bench-theory)）对 `Benchmark Radar v0.18.0` 的审计结果如下：

- 在 **2,908** 条带材料索引的目录记录中，**55.6%** 没有代码，**86.0%** 没有数据集，**52.2%** 两者都没有。
- 在 **1,335** 个 GitHub 代码仓中，**5.5%** 的链接返回 404，**4.5%** 只有占位内容。在创建超过 30 天的 **753** 个代码仓中，**72.4%** 的活跃期不超过 30 天，活跃期中位数为 **7.0** 天。
- 在 **1,238** 条带分数的目录记录中，**83.8%** 覆盖的模型少于 10 个。

对 benchmark 作者而言，发布时同时公开代码、数据集和评测协议，并在发布后持续维护代码仓，是他人复用该 benchmark 的前提。

## 新兴实验室的数据战略与古德哈特定律对研究者的影响

- 掌控数据闭环，将 N−1 代技术商品化（`Devalue Your Own Tech`）：Weiran Xu（[Devaluing Your Own Technology](https://benchmark-radar.org/blog/devalue-your-own-tech/)）建议创业团队不要采购来源不明、经过多次转手的供应商数据集。他的说法是*“吃什么决定你是什么”*：供应商未记录的失败样本过滤和合成数据污染，会在不被察觉的情况下限制后训练所能达到的上限。掌握真实用户工作流的团队可以开源蒸馏后的 **N−1** 代能力，扩大生态采用，同时持续收集专有的 **N+1** 代前沿失败轨迹。持续的数据生产由此取代算力，成为新的竞争壁垒。
- 警惕“没有灵魂的卓越”：量化排行榜对研究者的影响，不小于它对模型权重的影响。清华大学博士研究生杨俊枭（Junxiao Yang，[Excellence Without a Soul](https://benchmark-radar.org/blog/junxiao-excellence-without-a-soul/)）分析了**古德哈特定律在研究者身上的表现**：按“优秀的绵羊”方式培养的学者擅长朝固定的 SOTA 目标高效推进，但指标饱和后难以确定研究方向。benchmark 构建者需要培养独立的**研究品味（research taste）**，在排行榜出现之前先定义重要的问题。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。我们尽量做到，每条信息都附有公开来源，可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。
