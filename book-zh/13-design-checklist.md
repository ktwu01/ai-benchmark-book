<!-- book-nav-start -->
[← 上一章](12-human-oversight-and-provenance.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/13-design-checklist.md) · **简体中文**
<!-- book-nav-end -->

# 第 13 章：设计清单、动态治理与参考文献

设计一项经得起时间检验的 AI benchmark，一半是统计测量科学，另一半是对抗性软件治理工程。在斯坦福 CS329Z 课程中，John Yang（[What Makes an Agent Benchmark Good?](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/)）将 benchmark 架构概括为**处于永恒张力中的七项竞争品质**：*有挑战性*（静态测试一旦进入 `70%–90%` 区间便迅速丧失信噪比）、*有区分度*（`0%` 与 `100%` 无法提供任何比较信息）、*自然真实*（源自真实工作流，而非把 200 个 issue 生硬塞进同一段人造提示词）、*易于运行*（低摩擦的容器化配置直接决定社区采用率）、*易于验证*、*可解释*（随附可视化轨迹阅读器），以及*持久耐用*（抵御 3.8 个月半衰期的快速坍缩）。将其中任何单一品质推向极端——例如把题目做得脱离实际地难（`0%` 通过率）或使用廉价的文本正则评分器（如 `ESM-Bench` 所揭示的假阳性放行）——都会直接毁掉整台测量仪器。

## v1.0 Benchmark 发布前 14 项门禁清单

在公开发布一项 benchmark，或将内部评测集设为生产上线门禁之前，请逐条核验以下全部 14 项门禁：

| # | 发布门禁 | 最低定量与工程标准 |
|---:|---|---|
| 1 | **决策声明与 BFE 等级** | 明确声明该评测属于*指南针（compass）*还是*合格证（certificate）*范畴（第 2 章），依据 10 项边界测试标定 BFE **L0–L12** 等级（第 3 章），并对混合等级赛道分列报告。 |
| 2 | **预先注册基线** | 在完全一致的匹配协议下，评测平凡启发式规则、零样本开源权重模型及人类参考基线（第 2 章）。 |
| 3 | **统计检验力与尾部风险** | 基于配对 McNemar 检验力确定题目规模（`calc.py power`），对同仓题目做聚类自助法置信区间（$n_{\text{eff}}$），并用 Clopper-Pearson 上界约束罕见危害率（`calc.py rare-failure`，第 4 章）。 |
| 4 | **锁定协议多元组** | 锁定 `(version, split, scaffold, token_budget, stop_signal, wait_accounting, verifier_sha)`，任一维度变更必须断开历史趋势线（第 1 章、第 5 章）。 |
| 5 | **随机性与帕累托前沿** | 在 2D/3D 成本—准确率—延迟帕累托前沿上同时报告 `pass@k` 与 `pass^k`（`calc.py passk`）；超时一律计入失败（第 5 章）。 |
| 6 | **有效天花板与生存计划** | 估计扣除错题率后的有效天花板 $C_{\text{eff}} = 1 - d$（`calc.py defect-ceiling`），追踪右删失生存剩余空间，并预设 75% 退役触发线（第 6 章）。 |
| 7 | **反数据污染防线** | 嵌入金丝雀 GUID，随附程序化同构变体生成器（`Putnam-AXIOM` 范式），并维护滚动式实时截止队列或盲测私有保留集（第 7 章）。 |
| 8 | **独立规约归属** | 严禁被测 Agent 自行编写形式化规约、单元测试或评分量表（`VeriBench`，`calc.py spec-gap`，第 8 章）。 |
| 9 | **经校准的验证器与 Oracle** | 执行真实系统终态检查（绝不用补丁文本正则）；在 CI 中随附 100% 满分参考解（oracle）；用 Rogan-Gladen（`calc.py judge`）与可证伪性质测试校准 LLM 裁判（第 8 章）。 |
| 10 | **零信任沙箱评测外壳** | 将评分置于 Agent 容器外部独立执行，清洗 `.git` 远端与日志，显式消融 B1–B3 指导梯度（`ASI-Bench`），并记录结构化崩溃退出码（第 9 章）。 |
| 11 | **轨迹优先的任务构建** | 将复合工作流 $A = B \to C \to D$ 拆解至子阶段可解；人工逐条精读通过与失败轨迹，根除内核绕过与共享缓存漏洞（第 10 章）。 |
| 12 | **轨迹打包生产飞轮** | 采用前缀 / 树感知的轨迹打包存储完整工具调用 span 树（`calc.py trace-bloat`），并将线上回归故障自动转化为沙箱门禁测试（第 11 章）。 |
| 13 | **溯源账本与反垃圾可读性** | 维护仅追加会话证据账本（绝不单靠 Git 尾注），惩罚低可读性垃圾输出（slop），并附上具名签署的许可用途安全论证（第 12 章）。 |
| 14 | **逐题响应矩阵公开** | 遵循 Benchmark Radar 的*沉默法则（silence rule）*公开原始 `系统 × 题目` 响应矩阵（`0 / 1 / NA`）——绝不插补未知值，也绝不跨异构来源强行取平均（第 1 章）。 |

## 动态治理：统计错题分诊与许可用途重认证

面对动辄数以百万计的模型响应，纯靠人工专家逐题普查无法线性扩展；但疏于维护的 benchmark 又会在短短数月内腐化失效。在 *Fantastic Bugs and Where to Find Them in AI Benchmarks*（Truong 等人，NeurIPS 2025；参见 [Why AI Benchmarks Are Broken](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/)）中，研究者利用项目反应理论（IRT）筛选区分度异常的题目——即强模型持续答错、弱模型反而答对的反常试题——取得了高达 **84% 的错题审计精确率（横跨 9 个 benchmark 被标记的 `42 of 50`，即 50 道题中有 42 道被确认为缺陷错题）**。成熟的动态治理应当将 IRT 异常分诊与语义化版本控制（`v1.0 → v1.1`）、不可篡改的勘误变更日志相结合，并在基座权重、检索索引或 MCP 工具权限发生变更时，强制触发**许可用途（Permitted Use）重新认证**。

## 参考文献与官方引文

1. **Wu, K., Zhang, W., Zhou, J., Han, P., Bao, Q., Shang, E., Wang, J., Wang, J., Xu, W., Lu, S., Li, Y., Mizrahi Celekli, R., Ravshanov, L., Bian, Y., Han, X., Khan, F., & Shi, L.** (2026). *Benchmark Radar: A Living Database and Search Engine for AI Benchmarks and Evaluation*. `arXiv:2609.11115v5`（[arxiv.org/abs/2609.11115](https://arxiv.org/abs/2609.11115)；在线平台：[benchmark-radar.org](https://benchmark-radar.org)；数据集：[huggingface.co/datasets/ktwu01/benchmark-radar](https://huggingface.co/datasets/ktwu01/benchmark-radar)）。
2. **Wu, K., Shang, E., Xu, J., & Yang, X.** (2026). *Benchmarks' First Exam: 13 Levels of AI Benchmarks*. `arXiv:2612.02337`（[arxiv.org/abs/2612.02337](https://arxiv.org/abs/2612.02337)；[benchmarkfirstexam.com](https://benchmarkfirstexam.com)；[benchmark-radar.org/bfe/](https://benchmark-radar.org/bfe/)）。
3. **Wu, K., Cao, Y., Mai, G., & Liu, Z.** (2026). *ESM-Bench: A Benchmark for Evaluating Whether AI Agents Understand Earth System Model Physics and Code*. HydroML 2026, `arXiv:2611.28477`（[arxiv.org/abs/2611.28477](https://arxiv.org/abs/2611.28477)）；配套 **Wu, K.** (2026), *Noah-MP-bench: Are AI-Generated Land Surface Model Changes Physically Consistent?*, Zenodo（[doi.org/10.5281/zenodo.24884493](https://doi.org/10.5281/zenodo.24884493)）。
4. **Wu, K., Huang, Z., & Geng, H.** (2026). *What Git Does Not Record: Provenance Legibility in Two AI-Assisted Research Repositories*. NeurIPS 2026 Workshop on AI-Native Academia, `arXiv:2610.28655`（[arxiv.org/abs/2610.28655](https://arxiv.org/abs/2610.28655)；[doi.org/10.5281/zenodo.25428518](https://doi.org/10.5281/zenodo.25428518)）。
5. **Zhou, J., Sun, Z., Li, B., ..., Wu, K., ..., Shang, E., ..., & Xie, J.** (2026). *ASI-Bench: At the Dawn of Artificial Superintelligence*. `arXiv:2608.17271`（[arxiv.org/abs/2608.17271](https://arxiv.org/abs/2608.17271)）。
6. **Xu, W., Li, S., Ye, T., ..., Wu, K., ..., & Zhang, W.** (2026). *ResearchClawBench: A Benchmark for End-to-End Autonomous Scientific Research*. `arXiv:2606.07591`（[arxiv.org/abs/2606.07591](https://arxiv.org/abs/2606.07591)）；**Geng, H., Huang, Z., Li, H., Li, W., Wu, K., ..., & Yang, L.** (2026). *ScienceIDE: Turning World's Scientific Codebase into Agent Learnable Environments*. `arXiv:2609.19134`（[arxiv.org/abs/2609.19134](https://arxiv.org/abs/2609.19134)）；**Li, X., Hao, Y., Hou, J., ..., Wu, K., ..., & Song, D.** (2026). *MatrAIx: Simulating the World with 8.3 Billion Persona Agents*. `arXiv:2608.04205`（[arxiv.org/abs/2608.04205](https://arxiv.org/abs/2608.04205)）。
7. **Benchmark 半衰期与协议感知饱和度审计**（`Benchmark Radar v0.16.0`）：[github.com/ktwu01/benchmark-half-life-paper](https://github.com/ktwu01/benchmark-half-life-paper)；配合 **Zhu, J., & Cat, Z.** (2026), *Benchmarks' Last Exam*, `arXiv:2611.27622`（[arxiv.org/abs/2611.27622](https://arxiv.org/abs/2611.27622)；`benchmarks-last-exam.com`）。
8. **基础测量学、统计学与效度研究：** **Box, G. E. P.** (1976, *JASA* 71(356), 791–799; 1979, in *Robustness in Statistics*, pp. 201–236)；**Rogan, W. J., & Gladen, B.** (1978, *Am. J. Epidemiol.* 107(1), 71–76)；**Bessembinder, H.** (2018, *J. Financ. Econ.* 129(3), 440–457)；**Recht, B., Roelofs, R., Schmidt, L., & Shankar, V.** (2019, ICML, `arXiv:1902.10811`)；**Chen, M., et al.** (2021, `arXiv:2107.03374`)；**Madaan, L., et al.** (2024, `arXiv:2406.10229`)；**Gulati, A., Miranda, B., et al.** (2025, *Putnam-AXIOM*, ICML, `arXiv:2508.08292`)；**Rahman, M. S., Khatoonabadi, S., & Shihab, E.** (2025, `arXiv:2510.26130`)；**Starace, G., et al.** (2025, *PaperBench*, `arXiv:2504.01848`)；**Truong, S. T., et al.** (2025, *Fantastic Bugs and Where to Find Them in AI Benchmarks*, NeurIPS)；**Akhtar, M., Reuel, A., et al.** (2026, *When AI Benchmarks Plateau*, ICML, `arXiv:2602.16763`)；**Hardy, M., et al.** (2026, *AI Cartography*, ICML / PMLR v306)；**Schaeffer, R., et al.** (2026, `arXiv:2601.04301`)；**Desai, U., et al.** (2026, *What AI Benchmarks Actually Measure*, `arXiv:2609.08812`)；**Truong, S. T., & Koyejo, S.** (2026, *AI Measurement Science*, Stanford AIMS)；**Miranda, B., et al.** (2026, *VeriBench* & *CertJudge*, Stanford PhD Defense `PURL qs076nf2423` / ICML 2026 Workshops)。
9. **Benchmark Radar 深度评论与实证研究专栏（`benchmark-radar.org/blog/`）：** [All Benchmarks Are Wrong, Some Are Useful](https://benchmark-radar.org/blog/all-benchmarks-are-wrong-some-are-useful/) · [15 Agent Eval Techniques](https://benchmark-radar.org/blog/akshay-agent-eval-techniques/) · [Opik's Self-Repairing Harness](https://benchmark-radar.org/blog/akshay-self-repairing-agent-harness/) · [An Index Fund Is the Baseline to Beat](https://benchmark-radar.org/blog/antibearthesis-game-of-money/) · [Warp on Evals](https://benchmark-radar.org/blog/warp-agent-evals/) · [GPT-6.3's Multimodal Side Channels](https://benchmark-radar.org/blog/gpt-6-3-astra-side-channel/) · [Excellence Without a Soul](https://benchmark-radar.org/blog/junxiao-excellence-without-a-soul/) · [PostHog $50M to $100M ARR](https://benchmark-radar.org/blog/posthog-100m-arr/) · [Braintrust: The Observability Agent](https://benchmark-radar.org/blog/braintrust-observability-agent/) · [Preserving Human Understanding](https://benchmark-radar.org/blog/preserving-human-understanding/) · [Stanford CS329Z Benchmark Design](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/) · [Devaluing Your Own Technology](https://benchmark-radar.org/blog/devalue-your-own-tech/) · [The Business Behind the Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/) · [A Survival Guide for the Big Bench Era](https://benchmark-radar.org/blog/big-bench-survival-guide/) · [Levels of Benchmarks](https://benchmark-radar.org/blog/levels-of-benchmarks/) · [Why AI Benchmarks Are Broken (Stanford AIMS)](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/)。
