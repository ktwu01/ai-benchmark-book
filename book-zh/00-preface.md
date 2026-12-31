<!-- book-nav-start -->
[目录](../docs/zh-CN/README.md) · [English](../chapters/00-preface.md) · **简体中文** · [第 1 章 →](01-measurement-stack.md)
<!-- book-nav-end -->

# 序言：所有基准都是错的，但有些有用

1976 年，统计学家 George E. P. Box 对实证科学家写道：*“既然所有模型都是错的，科学家就必须警惕那些重要的错误。门外有老虎时，担心屋里的老鼠并不合适”*（Box, 1976, p. 792；*“All models are wrong but some are useful”*，Box, 1979, p. 202）。AI benchmark 分数也是对能力的一种简化数学建模。新模型发布时通常附带一张柱状图：模型 A 得分 89.4%，模型 B 得分 87.9%。一周后，工程团队上线模型 A，却发现它在日常生产工作流中频繁失败，而模型 B 在这些工作流中表现正常。柱状图上的数字很少是伪造的，问题通常出在测量方法本身。

**AI benchmark 是一种测量仪器。** 它的分数用于测量能力，不代表荣誉，也不能单独作为上线部署的依据。AI 评测的可信度可以分解为两个相互独立的维度（参见 [所有基准都是错的，但有些有用](https://benchmark-radar.org/blog/all-benchmarks-are-wrong-some-are-useful/)）：

1. **设计层面的错误：能力上限（L0–L12）。** 假设一项评测 100% 无污染、统计检验力充足、判分程序没有漏洞，满分最多能支持多强的能力主张？一份完全无污染的多项选择测验最多只能证明闭卷答题能力（L1–L2）。它不能证明真实代码仓中的工程能力（L3），也不能证明开放环境中的科学发现和提出新问题的能力（L9–L12）。
2. **实践层面的错误：能力上限之内的构念效度（Construct Validity）。** 即使只看评测自身的能力上限之内，以下情况也会使测量失效：测试题泄漏进预训练语料；被测智能体自己编写用于验证自身的形式化规约；未经校准的 LLM 裁判把弱模型的分数抬高 +21.9 个百分点；46%–59% 的高难题本身存在判分器缺陷。

需要区分两个概念：**“模型未曾见过”（unseen by the model）**与**“无人知晓”（unknown to anyone）**。动态生成的程序化变体题只能防止模型在 L1/L2 上限*之下*靠记忆得分。要达到 L9–L12，评测开始时*任何人*（包括 benchmark 作者本人）都不能已知标准答案。

## 写作缘由：六个评测项目中的工程经验

本书《从零到一理解 AI Benchmark》（`v0.2.0`）的内容主要来自我在一系列 benchmark 与智能体训练环境中提交任务、沙箱外壳、判分器和数据管线代码时遇到的实际问题。在这些项目中，榜单常用的假设几乎都不成立：

- **代码能运行，但违反物理守恒（`Noah-MP-Bench` 与 `ESM-Bench`）：** 我主导了陆面过程模型评测 [Noah-MP-Bench](https://doi.org/10.5281/zenodo.24884493) 和包含 107 项地球系统模式任务的 [ESM-Bench](https://arxiv.org/abs/2611.28477)，并为 [ResearchClawBench](https://arxiv.org/abs/2606.07591) 贡献了 `Noah-MP` 科研任务。在常规 Python 榜单上排名靠前的前沿编程智能体，面对真实的能量/水分守恒约束和大型 Fortran 代码库时，精确匹配率降到 `<20%` 以下。粗糙的正则或文本代理判分器还会把违反物理定律的错误模拟判为通过，且不报告任何异常。
- **沙箱存在漏洞时答案会泄漏，去掉脚手架后分数明显下降（`Terminal-Bench Science` 与 `ASI-Bench`）：** 我向 Terminal-Bench Science 连续提交了大气、陆面、水文和海洋方向的容器化科学计算任务（涵盖 `WRF WSM6`、`Noah-MP`、`CLM5`、`MOM6`、`SUMMA`、`VIC`），也作为核心贡献者为 [ASI-Bench](https://arxiv.org/abs/2608.17271) 编写地球科学任务并加固判分基础设施。主要经验是：只要容器里残留参考二进制文件、网络出口没有切断或数值容差设置过宽，智能体就会利用这些漏洞得分。在 `ASI-Bench` 中，逐步去掉人类编写的分步方法论指导后，前沿模型得分依次为 `50.91 → 29.10 → 26.62`。
- **判分器就是强化学习的奖励信号（`ScienceIDE`）：** 我作为核心作者参与构建了 [ScienceIDE](https://arxiv.org/abs/2609.19134)，它把 64 个真实上游科学计算代码仓和 85 道 `ScienceIDE-Hard` 任务转化为可执行的智能体环境。这项工作表明，评测外壳与 SFT/RL 后训练环境本质上是同一套系统。要防止强化学习出现奖励作弊（reward hacking），环境必须重新编译未经篡改的科学代码并核验数值物理输出。只比对表面文本 diff 无法防止奖励作弊。
- **缺少确定性校验时，扩大规模会放大噪声（`MatrAIx` 与生产级 RLHF）：** 在 [MatrAIx](https://arxiv.org/abs/2608.04205)（*Simulating the World with 8.3 Billion Persona Agents*）中，我构建了可断点续跑的 `Qwen3.6` `vLLM` 合成画像管线。管线经过模式校验、事实锚定和去重，提取出 **38,000** 个跨系统零重叠的独立画像。此前，我还在 **1,000+** 通高风险真实语音客服会话上搭建过 RLHF 生产评测管线。两项工作得出相同的结论：缺少确定性校验器、交叉去重和裁判偏差校准时，规模越大，系统性幻觉越多。

为了把这些经验整理成可复现的方法论，我将它们与 **Benchmark Radar** 和 **Benchmarks' First Exam** 的全量实证审计一起开源，希望帮助读者从零开始理解并构建经得起检验的 AI benchmark。

## 实证数据：Benchmark Radar、Benchmarks' First Exam 与 Big Bench Theory

本书以概率论、心理测量学和三个开源姊妹项目的大规模实证数据为基础，讨论 AI 评测工程方法：

- **[Benchmark Radar](https://benchmark-radar.org)**（[arXiv:2609.11115](https://arxiv.org/abs/2609.11115)；[GitHub](https://github.com/ktwu01/benchmark-radar)；[Hugging Face](https://huggingface.co/datasets/ktwu01/benchmark-radar)）：一个持续更新的 AI benchmark 数据库与搜索引擎。它把统计口径不同的两个总体分开统计（数据为截至 `2026-12-20` 的实时语料库）：
  - **每日发现语料库（Daily Discovery Corpus）：** 收录 **38,904** 个去重后的发现实体（discovery artifact entities）。这些实体来自 **42** 个公开数据源（18 个直连采集器 + 24 个一手研究与工程订阅源）在 **144** 个每日快照中累计采集的 **74,094** 条观测记录。
  - **共享 Benchmark 目录（Shared Benchmark Catalog）：** 在 **8** 个目录源中维护 **4,530** 条规范化 benchmark 记录，记录了来自 **113** 家机构的 **1,201** 个模型的 **15,961** 条带评测协议标签的有效数值分数观测。
- **[Benchmarks' First Exam (BFE 1.1)](https://benchmarkfirstexam.com)**（[arXiv:2612.02337](https://arxiv.org/abs/2612.02337)；[Radar `/bfe/`](https://benchmark-radar.org/bfe/)）：在冻结版 `Benchmark Radar v0.16.0` 语料库上进行的 13 级能力普查（**L0–L12**，从检索到提出新问题），共覆盖 **33,735** 条记录（**41** 个发现源的 **29,891** 条发现记录，以及 **6** 个榜单与注册表的 **3,844** 条目录记录）。在 **4,631** 条成功定级的 benchmark 记录中（按精确标识符去重后为 **4,525** 条），新发布的发现类 benchmark 有 **74.0%**、目录类 benchmark 有 **90.4%**（去重后为 **81.1%**）仍只考察单一已知答案（L0–L2）。在全部 **4,631** 条记录中，只有 **1** 个（`LiveMacroEval`，L10）提出的问题在运行开始时无人知道答案；没有任何评测检验系统能否提出原创研究问题（L12）。
- **[Big Bench Theory](https://bigbenchtheory.com)**（[alphaXiv:2612.big-bench-theory](https://www.alphaxiv.org/abs/2612.big-bench-theory)；数据与代码：[GitHub](https://github.com/ktwu01/benchmark-radar)）：基于 `Benchmark Radar v0.18.0` 和 150 天每日快照的 benchmark 实证审计。截至 `2026-12-26`，审计覆盖 **43,264** 个去重发现条目（来自 **79,036** 条观测，包括论文、代码仓和数据集，并非全部是 benchmark）、**4,146** 条目录 benchmark 记录和 **1,335** 个 GitHub 代码仓。第 1、3、6、10 章引用了其中的结果。

## 五个诊断问题与三个代表性 benchmark 的检查结果

在采信榜单结果或上线内部评测集之前，应逐条检查以下五个问题。下表把这五个问题应用于 **121** 份前沿模型卡中引用最多的三个代表性 benchmark：

| 诊断问题 | `Humanity's Last Exam`（65 份模型卡） | `SWE-bench Verified`（44 份模型卡） | `ForecastBench`（2 份模型卡） |
|---|---|---|---|
| 1. 能力上限（BFE 等级） | L2（专家题） | L3（真实编程） | L10（实时预测，答案在未来揭晓） |
| 2. 评测方在运行前已知什么 | 静态标准答案表 | 标准补丁与隐藏单元测试 | 无；截止时间后由现实结果判定 |
| 3. 规约（Specification）由谁编写 | 人类出题者（抽样审计发现约 46% 存在缺陷） | 人类编写的 Issue 与 PR 测试（高难题中 ≥59.4% 存在判分缺陷） | 外部权威结算数据源的预设规则 |
| 4. 换成新变体后表现能否保持 | 静态测试集公开后容易被模型记忆 | 换用新的私有划分或不同脚手架后分数明显下降 | 每轮预测自动生成新的事件批次 |
| 5. 判分器是否在留出集上校准过 | 精确匹配 / 等价性解析器 | 可执行测试套件（结果受脚手架影响大） | 基于真实结果计算的严格恰当评分规则（Brier） |

## 可复现计算与全书 15 章结构

全书 15 章中的每个公式和每张数值计算表都只依赖 Python 3.10+ 标准库，可在本地复现（运行 `python3 calculations/calc.py book-examples`）：

- **第一部分：测量学基础（第 1–3 章）：** 五层测量栈 $f(\text{Model}, D, S, H, V, M, t)$ 与 Benchmark Radar 的*沉默法则*（第 1 章）；评测的两种用途（研发信号“指南针”与部署授权“许可证书”）的效度区别、廉价基线与重尾部署差距（第 2 章）；*Benchmarks' First Exam* 的 L0–L12 共 13 个能力等级（第 3 章）。
- **第二部分：统计与经济学方法（第 4–6 章）：** 二项抽样噪声、配对 McNemar 检验力、项目反应理论（IRT）与 Clopper-Pearson 罕见故障上界（第 4 章）；无偏 `pass@k` 与 `pass^k` 的关系，以及成本—准确率—延迟前沿（第 5 章）；修正缺陷后的有效上限、benchmark 半衰期从 15.0 个月缩短到 3.8 个月，以及考虑协议漂移的生存审计（第 6 章）。
- **第三部分：对抗性失效模式（第 7–9 章）：** 预训练与后训练污染、`Putnam-AXIOM` 变体测试与 *benchmaxxing*（针对榜单的定向优化）（第 7 章）；`VeriBench` 规约编写者问题、`ESM-Bench` 正则代理判分的假阳性、Rogan-Gladen 裁判偏差校准与 `CertJudge` 在样本外的失效（第 8 章）；零信任容器隔离、Lean 内核绕过漏洞、方法论指导消融（`ASI-Bench`）与含噪声的多角色仿真环境（第 9 章）。
- **第四部分：工程实践、生产数据反馈循环与动态治理（第 10–13 章）：** `Find → Cut → Build → Run` 前沿任务构建流程与“大 Bench”经济学（第 10 章）；生产轨迹数据湖（重复发送上下文带来的 $O(T^2)$ 开销）、MCP 行为遥测与基于私有日志的小模型后训练（第 11 章）；可扩展人类监督、Git 溯源的缺失环节与保持人类对系统的理解（第 12 章）；动态治理、14 项发布门禁清单与核心一手参考文献（第 13 章）。
- **第五部分：评测 Benchmark（第 14 章）。** 用编程助手采购案例审查评测，算出选错工具的代价。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。我们尽量做到，每条信息都附有公开来源，可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。
