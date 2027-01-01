<!-- book-nav-start -->
[← 上一章](12-human-oversight-and-provenance.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/13-design-checklist.md) · **简体中文** · [下一章 →](14-benchmarking-benchmarks.md)
<!-- book-nav-end -->

# 第 13 章：设计清单、动态治理与参考文献

设计一项能长期使用的 AI benchmark，一半工作属于统计测量，另一半属于对抗性的软件治理。在斯坦福 CS329Z 课程中，John Yang（[What Makes an Agent Benchmark Good?](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/)）把 benchmark 设计概括为**七项相互制约的品质**：*有挑战性*（静态测试的分数进入 `70%–90%` 区间后，信噪比很快下降）、*有区分度*（`0%` 和 `100%` 都不提供比较信息）、*自然真实*（任务来自真实工作流；把 200 个 issue 套进同一段人造提示词不满足这一要求）、*易于运行*（容器化配置的步骤多少决定社区采用率）、*易于验证*、*可解释*（附带可视化的轨迹查看器），以及*持久耐用*（在 3.8 个月的半衰期下仍可使用）。把其中任何一项推到极端，都会使测量失效。例如，把题目做得难到脱离实际（`0%` 通过率），或使用廉价的文本正则评分器（`ESM-Bench` 揭示了这类评分器放行假阳性的问题）。

Reuel 等人的 *BetterBench*（斯坦福，NeurIPS 2024 spotlight，[arXiv:2411.12990](https://arxiv.org/abs/2411.12990)）把 benchmark 质量变成可以逐项打分的审计。它在 benchmark 生命周期的 5 个阶段（设计、实现、文档、维护、退役；前 4 个阶段有具体标准）上定义了 **46** 条最佳实践，并据此为 **24** 个 AI benchmark 打分（16 个面向基础模型，8 个面向非基础模型）。不同 benchmark 的质量差别很大。实现阶段得分最低，其次是维护阶段。多数 benchmark 没有报告结果的统计显著性，其他人也难以复现其结果。作者发布了一份最低质量保证清单，并在 [betterbench.stanford.edu](https://betterbench.stanford.edu) 持续为新的 benchmark 打分。下文的门禁 3、4 和 14 针对的正是他们最常发现的这两类缺口。

## v1.0 Benchmark 发布前 14 项门禁清单

在公开发布一项 benchmark，或把内部评测集设为生产上线门禁之前，逐条核验以下 14 项门禁：

| # | 发布门禁 | 最低定量与工程标准 |
|---:|---|---|
| 1 | 决策声明与 BFE 等级 | 声明该评测属于*指南针（compass）*还是*合格证（certificate）*（第 2 章）；依据 10 项边界测试确定 BFE **L0–L12** 等级（第 3 章）；混合等级的赛道分开报告。 |
| 2 | 预先注册基线 | 在完全相同的匹配协议下，评测简单启发式规则、零样本开源权重模型和人类参考基线（第 2 章）。 |
| 3 | 统计检验力与尾部风险 | 用配对 McNemar 检验力确定题目数量（`calc.py power`）；对来自同一代码仓的题目计算聚类自助法置信区间（$n_{\text{eff}}$）；用 Clopper-Pearson 上界估计罕见危害率的上限（`calc.py rare-failure`，第 4 章）。 |
| 4 | 锁定协议多元组 | 锁定 `(version, split, scaffold, token_budget, stop_signal, wait_accounting, verifier_sha)`；任一维度变更时，断开历史趋势线（第 1 章、第 5 章）。 |
| 5 | 随机性与帕累托前沿 | 在 2D/3D 成本—准确率—延迟帕累托前沿上同时报告 `pass@k` 和 `pass^k`（`calc.py passk`）；超时计为失败（第 5 章）。 |
| 6 | 有效天花板与生存计划 | 估计扣除错题率后的有效天花板 $C_{\text{eff}} = 1 - d$（`calc.py defect-ceiling`），追踪右删失的生存剩余空间，并预先设定 75% 的退役触发线（第 6 章）。 |
| 7 | 防数据污染措施 | 嵌入金丝雀 GUID，附带程序化同构变体生成器（`Putnam-AXIOM` 方法），并维护滚动更新的实时截止队列或盲测私有保留集（第 7 章）。 |
| 8 | 独立规约归属 | 被测 Agent 不得自行编写形式化规约、单元测试或评分量表（`VeriBench`，`calc.py spec-gap`，第 8 章）。 |
| 9 | 经校准的验证器与 Oracle | 检查真实系统的最终状态，不用正则表达式匹配补丁文本；在 CI 中附带得分 100% 的参考解（oracle）；用 Rogan-Gladen（`calc.py judge`）和可证伪性质测试校准 LLM 裁判（第 8 章）。 |
| 10 | 零信任沙箱评测外壳 | 在 Agent 容器外部独立执行评分，清除 `.git` 远端和日志，对 B1–B3 指导梯度做显式消融（`ASI-Bench`），并记录结构化的崩溃退出码（第 9 章）。 |
| 11 | 轨迹优先的任务构建 | 拆分复合工作流 $A = B \to C \to D$，使每个子阶段都可解；人工逐条阅读通过和失败的轨迹，修复内核绕过和共享缓存漏洞（第 10 章）。 |
| 12 | 轨迹打包的生产飞轮 | 用前缀 / 树感知的轨迹打包存储完整的工具调用 span 树（`calc.py trace-bloat`），并把线上回归故障自动转化为沙箱门禁测试（第 11 章）。 |
| 13 | 溯源账本与防低质输出的可读性 | 维护仅追加的会话证据账本（不只依赖 Git 尾注），惩罚可读性低的低质输出（slop），并附上具名签署的许可用途安全论证（第 12 章）。 |
| 14 | 公开逐题响应矩阵 | 按 Benchmark Radar 的*沉默法则（silence rule）*公开原始 `系统 × 题目` 响应矩阵（`0 / 1 / NA`）；不插补未知值，也不跨异构来源取平均（第 1 章）。 |

## 评测为什么会被采用：Jason Wei 的实践标准

上面 14 项门禁保证测量质量，但不保证有人使用这项 benchmark。Jason Wei 构建过 `MGSM` 和 `BIG-Bench Hard` 两个评测。他用使用情况定义成功的评测：重要论文报告它，社区信任它（[*Successful language model evals*](https://www.jasonwei.net/blog/evals)，2024）。他举的例子是 `GLUE`/`SuperGLUE`、`MMLU`、`GSM8K`、`MATH` 和 `HumanEval`。每一个都有一篇影响很大的论文在上面报告了突破：BERT 对应 `GLUE`；Gopher、Chinchilla 和 Flan-PaLM 对应 `MMLU`；思维链提示对应 `GSM8K`；Minerva 对应 `MATH`；Codex 对应 `HumanEval`。每一个的高分含义也容易理解，例如能解小学数学应用题。Wei 列出评测失败的 7 种原因。每一种都对应本书的一项门禁或品质：

| 失败原因（Wei，2024） | 原文中的例子 | 本书的对应位置 |
|---|---|---|
| 题目太少 | 训练过程中，分数在相邻检查点之间大幅波动。他建议至少 1,000 道题，多项选择题需要更多。`GPQA` 的分数随提示词变化，因此难以使用。 | 门禁 3（第 4 章） |
| 标注错误 | `GPT-4` 答错 Natural Questions 的一道题时，标准答案出错的可能性已经大于模型出错的可能性，所以他停用了 NQ。 | 门禁 6，有效天花板 $C_{\text{eff}} = 1 - d$（第 6 章） |
| 过于复杂 | 第一版 `HELM` 的指标和子集太多。他想不出哪个优秀评测没有单一数字指标。 | CS329Z 的*可解释*（见本章开头）；门禁 1（第 2 章） |
| 运行成本太高 | `BIG-Bench` 同时包含对数概率评测和生成评测，需要两套基础设施，子集多且部分子集很大。它提供了很多信号，但采用者很少。 | CS329Z 的*易于运行*（见本章开头）；门禁 10（第 9 章） |
| 任务没有意义 | `BIG-Bench Hard` 中的电影推荐、括号闭合等任务随模型规模提升，但高分不能支持关于智能的结论。 | 门禁 1，内容效度与构念效度（第 2 章） |
| 评分错误 | 研究者调试时如果不同意某一题的评分，可能直接放弃这个评测。应在答案解析和自动评分提示词上投入时间。 | 门禁 9（第 8 章） |
| 饱和过快 | `GLUE`/`SuperGLUE` 很快不再显示明显提升。摘要和翻译能力的提升速度快于相应评测的构建速度，这两类任务因此不再被测量。 | 门禁 6（第 6 章） |

原文还有 3 点超出测量质量本身：

- 推广需要投入。Wei 会主动替其他团队在他们的模型上运行自己的评测；模型表现好，对方就会推广这个评测。`HELM` 也替他人评测模型并公开结果。管理者的认可是最有效的激励之一，因为管理者会要求下属运行这个评测。
- 成对比较和模型生成的评测以清晰度换取覆盖面。LMSYS 这类人类成对评分在通用提示集上给出单一数字，并在大量样本上平均掉单题噪声，但无法确定语气、风格与正确性各占多少权重。他认为模型生成的评测不稳定，不会用合成数据构建需要长期使用的评测。
- 防污染需要同时有公开测试集和私有测试集。他引用 Chris Manning 的建议：公开一个测试集，保留一个私有测试集，并标记两者分数差异明显的模型（门禁 7，第 7 章）。

## 动态治理：统计错题分诊与许可用途重认证

模型响应的数量常以百万计，完全依靠人工专家逐题检查无法随规模扩展；缺少维护的 benchmark 又会在数月内失效。在 *Fantastic Bugs and Where to Find Them in AI Benchmarks*（Truong 等人，NeurIPS 2025；参见 [Why AI Benchmarks Are Broken](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/)）中，研究者用项目反应理论（IRT）筛选区分度异常的题目，即强模型持续答错、弱模型反而答对的题目。这一方法的错题审计精确率为 **84%**：在 9 个 benchmark 中被标记的题目里，`42 of 50`，即 50 道题中有 42 道被确认为错题。成熟的动态治理应把 IRT 异常分诊与语义化版本控制（`v1.0 → v1.1`）、不可篡改的勘误变更日志结合起来。基座权重、检索索引或 MCP 工具权限发生变更时，应重新进行**许可用途（Permitted Use）认证**。

## 参考文献与官方引文

1. **Wu, K., Zhang, W., Zhou, J., Han, P., Bao, Q., Shang, E., Wang, J., Wang, J., Xu, W., Lu, S., Li, Y., Mizrahi Celekli, R., Ravshanov, L., Bian, Y., Han, X., Khan, F., & Shi, L.** (2026). *Benchmark Radar: A Living Database and Search Engine for AI Benchmarks and Evaluation*. `arXiv:2609.11115v5`（[arxiv.org/abs/2609.11115](https://arxiv.org/abs/2609.11115)；在线平台：[benchmark-radar.org](https://benchmark-radar.org)；数据集：[huggingface.co/datasets/ktwu01/benchmark-radar](https://huggingface.co/datasets/ktwu01/benchmark-radar)）。
2. **Wu, K., Shang, E., Xu, J., & Yang, X.** (2026). *Benchmarks' First Exam: 13 Levels of AI Benchmarks*. `arXiv:2612.02337`（[arxiv.org/abs/2612.02337](https://arxiv.org/abs/2612.02337)；[benchmarkfirstexam.com](https://benchmarkfirstexam.com)；[benchmark-radar.org/bfe/](https://benchmark-radar.org/bfe/)）。
3. **Wu, K., Cao, Y., Mai, G., & Liu, Z.** (2026). *ESM-Bench: A Benchmark for Evaluating Whether AI Agents Understand Earth System Model Physics and Code*. HydroML 2026, `arXiv:2611.28477`（[arxiv.org/abs/2611.28477](https://arxiv.org/abs/2611.28477)）；配套 **Wu, K.** (2026), *Noah-MP-bench: Are AI-Generated Land Surface Model Changes Physically Consistent?*, Zenodo（[doi.org/10.5281/zenodo.24884493](https://doi.org/10.5281/zenodo.24884493)）。
4. **Wu, K., Huang, Z., & Geng, H.** (2026). *What Git Does Not Record: Provenance Legibility in Two AI-Assisted Research Repositories*. NeurIPS 2026 Workshop on AI-Native Academia, `arXiv:2610.28655`（[arxiv.org/abs/2610.28655](https://arxiv.org/abs/2610.28655)；[doi.org/10.5281/zenodo.25428518](https://doi.org/10.5281/zenodo.25428518)）。
5. **Zhou, J., Sun, Z., Li, B., ..., Wu, K., ..., Shang, E., ..., & Xie, J.** (2026). *ASI-Bench: At the Dawn of Artificial Superintelligence*. `arXiv:2608.17271`（[arxiv.org/abs/2608.17271](https://arxiv.org/abs/2608.17271)）。
6. **Xu, W., Li, S., Ye, T., ..., Wu, K., ..., & Zhang, W.** (2026). *ResearchClawBench: A Benchmark for End-to-End Autonomous Scientific Research*. `arXiv:2606.07591`（[arxiv.org/abs/2606.07591](https://arxiv.org/abs/2606.07591)）；**Geng, H., Huang, Z., Li, H., Li, W., Wu, K., ..., & Yang, L.** (2026). *ScienceIDE: Turning World's Scientific Codebase into Agent Learnable Environments*. `arXiv:2609.19134`（[arxiv.org/abs/2609.19134](https://arxiv.org/abs/2609.19134)）；**Li, X., Hao, Y., Hou, J., ..., Wu, K., ..., & Song, D.** (2026). *MatrAIx: Simulating the World with 8.3 Billion Persona Agents*. `arXiv:2608.04205`（[arxiv.org/abs/2608.04205](https://arxiv.org/abs/2608.04205)）。
7. **Benchmark 半衰期与协议感知饱和度审计**（`Benchmark Radar v0.16.0`）：[github.com/ktwu01/benchmark-half-life-paper](https://github.com/ktwu01/benchmark-half-life-paper)；配合 **Zhu, J., & Cat, Z.** (2026), *Benchmarks' Last Exam*, `arXiv:2611.27622`（[arxiv.org/abs/2611.27622](https://arxiv.org/abs/2611.27622)；`benchmarks-last-exam.com`）。
8. **基础测量学、统计学与效度研究：** **Box, G. E. P.** (1976, *JASA* 71(356), 791–799; 1979, in *Robustness in Statistics*, pp. 201–236)；**Rogan, W. J., & Gladen, B.** (1978, *Am. J. Epidemiol.* 107(1), 71–76)；**Bessembinder, H.** (2018, *J. Financ. Econ.* 129(3), 440–457)；**Recht, B., Roelofs, R., Schmidt, L., & Shankar, V.** (2019, ICML, `arXiv:1902.10811`)；**Chen, M., et al.** (2021, `arXiv:2107.03374`)；**Madaan, L., et al.** (2024, `arXiv:2406.10229`)；**Gulati, A., Miranda, B., et al.** (2025, *Putnam-AXIOM*, ICML, `arXiv:2508.08292`)；**Rahman, M. S., Khatoonabadi, S., & Shihab, E.** (2025, `arXiv:2510.26130`)；**Starace, G., et al.** (2025, *PaperBench*, `arXiv:2504.01848`)；**Truong, S. T., et al.** (2025, *Fantastic Bugs and Where to Find Them in AI Benchmarks*, NeurIPS)；**Akhtar, M., Reuel, A., et al.** (2026, *When AI Benchmarks Plateau*, ICML, `arXiv:2602.16763`)；**Hardy, M., et al.** (2026, *AI Cartography*, ICML / PMLR v306)；**Schaeffer, R., et al.** (2026, `arXiv:2601.04301`)；**Desai, U., et al.** (2026, *What AI Benchmarks Actually Measure*, `arXiv:2609.08812`)；**Truong, S. T., & Koyejo, S.** (2026, *AI Measurement Science*, Stanford AIMS)；**Miranda, B., et al.** (2026, *VeriBench* & *CertJudge*, Stanford PhD Defense `PURL qs076nf2423` / ICML 2026 Workshops)。
9. **Benchmark Radar 评论与实证研究文章（`benchmark-radar.org/blog/`）：** [All Benchmarks Are Wrong, Some Are Useful](https://benchmark-radar.org/blog/all-benchmarks-are-wrong-some-are-useful/) · [15 Agent Eval Techniques](https://benchmark-radar.org/blog/akshay-agent-eval-techniques/) · [Opik's Self-Repairing Harness](https://benchmark-radar.org/blog/akshay-self-repairing-agent-harness/) · [An Index Fund Is the Baseline to Beat](https://benchmark-radar.org/blog/antibearthesis-game-of-money/) · [Warp on Evals](https://benchmark-radar.org/blog/warp-agent-evals/) · [GPT-6.3's Multimodal Side Channels](https://benchmark-radar.org/blog/gpt-6-3-astra-side-channel/) · [Excellence Without a Soul](https://benchmark-radar.org/blog/junxiao-excellence-without-a-soul/) · [PostHog $50M to $100M ARR](https://benchmark-radar.org/blog/posthog-100m-arr/) · [Braintrust: The Observability Agent](https://benchmark-radar.org/blog/braintrust-observability-agent/) · [Preserving Human Understanding](https://benchmark-radar.org/blog/preserving-human-understanding/) · [Stanford CS329Z Benchmark Design](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/) · [Devaluing Your Own Technology](https://benchmark-radar.org/blog/devalue-your-own-tech/) · [The Business Behind the Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/) · [A Survival Guide for the Big Bench Era](https://benchmark-radar.org/blog/big-bench-survival-guide/) · [Levels of Benchmarks](https://benchmark-radar.org/blog/levels-of-benchmarks/) · [Why AI Benchmarks Are Broken (Stanford AIMS)](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/)。
10. **Wu, K., Liu, W., Xu, J., Zhang, X., Yang, X., Shang, E., & Li, X.** (2026). *Big Bench Theory: An Empirical Audit of AI Benchmarks, Goodhart Inversion, and What Replaces Them*. alphaXiv（[alphaxiv.org/abs/2612.big-bench-theory](https://www.alphaxiv.org/abs/2612.big-bench-theory)；[bigbenchtheory.com](https://bigbenchtheory.com)；数据与代码：[github.com/ktwu01/benchmark-radar](https://github.com/ktwu01/benchmark-radar)）。
11. **Wei, J.** (2024, May 24). *Successful language model evals*. 博客文章（[jasonwei.net/blog/evals](https://www.jasonwei.net/blog/evals)）。按采用情况和社区信任定义评测是否成功，列出 7 种失败原因，并记录 Chris Manning 关于公开 / 私有测试集的建议。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。我们尽量做到，每条信息都附有公开来源，可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。
