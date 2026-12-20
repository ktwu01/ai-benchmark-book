# 从零到一理解 AI Benchmark：定量分析、能力分级与评测设计

[![CI](https://github.com/ktwu01/ai-benchmark-book/actions/workflows/ci.yml/badge.svg)](https://github.com/ktwu01/ai-benchmark-book/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](../../LICENSE)
[![Stars](https://img.shields.io/github/stars/ktwu01/ai-benchmark-book?style=social)](https://github.com/ktwu01/ai-benchmark-book)

[English](../../README.md) · **简体中文** ← 当前 · [贡献新语言翻译](../i18n-guide.md)

> [!TIP]
> **在线阅读与本地复现（v0.2.0 —— 14 章定量技术专著）**
> - **多语言在线电子书**：[ktwu01.github.io/ai-benchmark-book/zh-CN/](https://ktwu01.github.io/ai-benchmark-book/zh-CN/)（[English Online Web Book](https://ktwu01.github.io/ai-benchmark-book/)）
> - **整书排版 PDF 下载**：[简体中文 PDF (`AI-Benchmark-Book-zh-CN.pdf`)](../../AI-Benchmark-Book-zh-CN.pdf) · [English PDF (`AI-Benchmark-Book.pdf`)](../../AI-Benchmark-Book.pdf)
> - **arXiv LaTeX 专著源码**：`arxiv/`（参见 [`CITATIONS.bib`](../../CITATIONS.bib) 获取 Benchmark Radar `arXiv:2609.11115` 与 Benchmarks' First Exam `arXiv:2612.02337` 标准引用条目）
> - **在 GitHub 上阅读 Markdown**：[简体中文版章节 (`book-zh/`)](../../book-zh/00-preface.md) · [English Chapters (`chapters/`)](../../chapters/00-preface.md)
> - **零依赖定量计算器**：纯 Python 3.10+ 标准库脚本 [`calculations/calc.py`](../../calculations/calc.py) 一键复现全书每一张数值测算表。

这是一部零水分、第一性原理导向的开源技术专著，系统剖析 AI benchmark 如何运转、为何失效，以及如何设计经得起时间与对抗博弈考验的评测集、执行外壳（harness）与生产级轨迹飞轮。

每一次重磅 AI 模型发布都伴随着醒目的柱状图——然而，在仅有 300 道题的 benchmark 上领先 2 个百分点在统计上与抛硬币噪声无异；静态 benchmark 的中位半衰期已**暴跌 75%（从 15.0 个月坍缩至 3.8 个月）**；自行编写 Lean 4 形式化规约的智能体在 **19.6%–25.5%** 的任务上漏写关键约束条款却能 100% 证明自己写出的定理；未经校准的 LLM 裁判会将弱模型虚高抬升 **+21.9 个百分点**；而在新发布的已定级 benchmark 中，仍有 **74.0%**（目录类 benchmark 中更高达 **90.4%**）停留在单一已知答案的考场答题（L0–L2）。

受 [*ai-infra-book*](https://github.com/bojieli/ai-infra-book) 与 [*ai-agent-book*](https://github.com/bojieli/ai-agent-book) 等第一性原理系统工程专著启发，本书从概率论、心理测量学、对抗系统工程以及两项开源姊妹工程的大规模实证数据出发，推演现代 AI 评测架构：

- **[Benchmark Radar](https://benchmark-radar.org)**（[arXiv:2609.11115](https://arxiv.org/abs/2609.11115)；[GitHub](https://github.com/ktwu01/benchmark-radar)；[Hugging Face](https://huggingface.co/datasets/ktwu01/benchmark-radar)）——严格隔离统计口径截然不同的两大总体（`2026-12-20` 实时语料库）：
  - **每日发现语料库（Daily Discovery Corpus）：** 收录 **38,904** 个去重发现实体（跨 **42** 个公开数据源、**144** 个每日快照累计采集 **74,094** 条观测证据）。
  - **共享 Benchmark 目录（Shared Benchmark Catalog）：** 跨 **8** 个目录源维护 **4,530** 条规范化 benchmark 记录（追踪来自 **113** 家机构的 **1,201** 个不同模型上的 **15,961** 条带评测协议标签的有效数值分数观测）。
- **[Benchmarks' First Exam (BFE 1.1)](https://benchmarkfirstexam.com)**（[arXiv:2612.02337](https://arxiv.org/abs/2612.02337)；[GitHub](https://github.com/ktwu01/benchmark-first-exam)；[Radar `/bfe/`](https://benchmark-radar.org/bfe/)）——包含 13 个能力等级（**L0–L12**，从检索一直到提出新问题）的评测标尺，已在冻结版 `Benchmark Radar v0.16.0`（共 **33,735** 条记录：跨 **41** 个发现源的 **29,891** 条发现记录与跨 **6** 个榜单和注册表的 **3,844** 条目录 benchmark，合计产出 **4,631** 条已定级记录 / 去重后 **4,525** 条）以及跨 **18** 家机构的 **121** 份前沿模型发布卡（`v0.18.0`）上完成系统审计。

## 全书目录（共 14 章）

| # | 章节 | 核心问题与关键定量工具 |
|---:|---|---|
| 00 | [序言：所有基准都是错的，但有些有用](../../book-zh/00-preface.md) | 为什么能力上限（L0–L12）与上限之下的构念效度决定了哪些尺子真正有用？ |
| 01 | [第 1 章：AI Benchmark 的解剖结构（五层测量栈）](../../book-zh/01-measurement-stack.md) | 为什么任何分数都是七元组 $f(\text{Model}, D, S, H, V, M, t)$？Radar 的*沉默法则*如何阻止聚合污染？ |
| 02 | [第 2 章：效度、基线与重尾部署决策](../../book-zh/02-validity-and-decisions.md) | 为什么可靠的研发“指南针”在重尾损失偏度下不能直接充当上线“许可证书”？ |
| 03 | [第 3 章：Benchmarks' First Exam —— AI Benchmark 的 13 个等级（L0–L12）](../../book-zh/03-levels-of-benchmarks.md) | 拿到及格分究竟需要什么最难能力？为何 **4,631** 条定级记录中仅 **1** 条触及 L9+？ |
| 04 | [第 4 章：样本量、心理测量学与统计检验力](../../book-zh/04-sample-size-and-power.md) | 配对 McNemar 检验（样本量省 2.7×）、IRT 与 Clopper-Pearson 上界（`0/1000 → ≤0.30%`）如何决定样本规模？ |
| 05 | [第 5 章：随机性、pass@k 与 pass^k，以及成本—延迟前沿](../../book-zh/05-stochasticity-and-cost.md) | `pass@k` 对比 `pass^k`、每任务 `$105–$234/task` 账单以及 Warp 成本—准确率—延迟三角如何重塑排名？ |
| 06 | [第 6 章：饱和、剩余空间与 Benchmark 半衰期](../../book-zh/06-saturation-and-half-life.md) | 为何中位半衰期从 `15.0 → 3.8` 个月暴跌？为何 **8 个近满分榜首记录无一（0/8）**能在同协议下跨日期复现？ |
| 07 | [第 7 章：数据污染、题目记忆与 Benchmaxxing](../../book-zh/07-contamination-and-leakage.md) | `Putnam-AXIOM` 动态变体、思维链题库识别自白与滚动私有划分如何揪出死记硬背与 *benchmaxxing*？ |
| 08 | [第 8 章：验证器、规约归属与裁判校准](../../book-zh/08-verifiers-and-judges.md) | `VeriBench` 自编规约漏洞、`ESM-Bench` 正则假阳性、Rogan-Gladen 偏差与 `CertJudge` 如何击穿判分器？ |
| 09 | [第 9 章：Agent 外壳、脚手架敏感性与泥泞仿真](../../book-zh/09-agentic-harnesses.md) | 零信任容器如何封堵 Lean 内核作弊、消融 `ASI-Bench` 方法指导并运行泥泞多角色协同仿真？ |
| 10 | [第 10 章：前沿任务构建与“大 Bench”经济学](../../book-zh/10-authoring-and-economics.md) | 如何通过 `Find → Cut → Build → Run` 打造前沿任务，并穿透 `$1,000–$2,000/item` 的“大 Bench”产业经济学？ |
| 11 | [第 11 章：生产级评测飞轮、轨迹湖与私有后训练](../../book-zh/11-production-flywheels.md) | 为何 96.7% 工具调用轨迹呈 $O(T^2)$ 膨胀？树状前缀压缩如何实现 `~113×–217×` 降本，并赋能 `500M–4B` 私有小模型反超巨无霸？ |
| 12 | [第 12 章：可扩展监督、溯源审计与人类理解力](../../book-zh/12-human-oversight-and-provenance.md) | 为何 Git `Co-Authored-By` 漏掉了 **97.4%** 的智能体提交？如何为静默虚假证书建立风险上界？ |
| 13 | [第 13 章：设计清单、动态治理与参考文献](../../book-zh/13-design-checklist.md) | 哪 14 道发布门禁、IRT 错题排障闭环（`84%` 精确率）与核心一手文献共同锚定了长寿 v1.0 benchmark？ |

## 配套零依赖定量计算工具（`calculations/calc.py`）

[`calculations/calc.py`](../../calculations/README.md) 仅依赖 **Python 3.10+ 标准库**（零第三方依赖）：

```bash
git clone https://github.com/ktwu01/ai-benchmark-book.git
cd ai-benchmark-book

# 一键复现全书 14 章所有数值测算表
python3 calculations/calc.py book-examples

# 第 4 章：配对 McNemar 对比非配对样本量（70% vs 73%, d=0.15 -> 样本量缩减 2.7x）
python3 calculations/calc.py power --p1 0.70 --p2 0.73 --discordance 0.15

# 第 4 章：精确 Clopper-Pearson 95% 风险上界（1,000 次试验 0 次严重事故 -> 0.30%）
python3 calculations/calc.py rare-failure --n 1000 --failures 0

# 第 5 章：验证器辅助能力上限（pass@k）对比无辅助自主可靠性（pass^k）
python3 calculations/calc.py passk --n 16 --c 8 --k 4

# 第 6 章：经缺陷修正的有效上限 C_eff = 1 - d 与真实剩余提升空间
python3 calculations/calc.py defect-ceiling --defect-rate 0.15 --observed 0.75

# 第 8 章：LLM-as-a-Judge 灵敏度/特异度偏差的 Rogan-Gladen 校准
python3 calculations/calc.py judge --p-obs 0.45 --q1 0.95 --q0 0.70

# 第 8 章与第 12 章：规约归属虚高幅度与人类监督后的残余静默假证书率
python3 calculations/calc.py spec-gap --self-pass 1.00 --omit-rate 0.255 --oversight-recall 0.50

# 第 11 章：二次方 O(T^2) 轨迹重发膨胀对比线性 O(T) 树状前缀打包压缩
python3 calculations/calc.py trace-bloat --turns 281 --avg-turn-kb 10 --reuse-ratio 0.882 --pack-overhead 0.10
```

## 本地构建与自动化校验

```bash
# 运行全部 10 个计算器子命令与章节结构的单元测试
python3 -m unittest discover -s tests -v

# 运行多语言章节对齐、相对链接、LaTeX 公式配对与中文术语规范检查
python3 scripts/check_i18n.py

# 从 chapters/*.md 与 book-zh/*.md 重新编译英文与简体中文整书 PDF（需安装 WeasyPrint）
python3 scripts/build_pdf.py --all-languages
```

## 引用格式（Citation）

如果本专著、书中的定量公式或配套计算器对您的科研与评测工程有所帮助，欢迎同时引用本书以及 **Benchmark Radar**（`arXiv:2609.11115`）；在使用 L0–L12 能力等级标尺时，请一并引用 **Benchmarks' First Exam**（`arXiv:2612.02337`）。完整的 BibTeX 条目见 [`CITATIONS.bib`](../../CITATIONS.bib)，机器可读元数据见 [`CITATION.cff`](../../CITATION.cff)：

```bibtex
@book{wu2026aibenchmarkbook,
  title     = {Understanding AI Benchmarks: Quantitative Analysis and Evaluation Design},
  author    = {Wu, Koutian},
  year      = {2026},
  edition   = {0.2.0},
  url       = {https://github.com/ktwu01/ai-benchmark-book}
}

@misc{wu2026benchmarkradarlivingdatabase,
  title         = {Benchmark Radar: A Living Database and Search Engine for AI Benchmarks and Evaluation},
  author        = {Wu, Koutian and Zhang, Wenjun and Zhou, Junjie and Han, Pengqian and Bao, Qiming and Shang, Ergan and Wang, Jiayu and Wang, Junkai and Xu, Wanghan and Lu, Songyuanyi and Li, Yixuan and {Mizrahi Celekli}, Rudy and Ravshanov, Lazizbek and Bian, Yaoliang and Han, Xudong and Khan, Faizan and Shi, Lin},
  year          = {2026},
  eprint        = {2609.11115},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  doi           = {10.48550/arXiv.2609.11115},
  url           = {https://arxiv.org/abs/2609.11115}
}

@misc{wu2026bfe,
  title         = {Benchmarks' First Exam: 13 Levels of AI Benchmarks},
  author        = {Wu, Koutian and Shang, Ergan and Xu, Jiajun and Yang, Xinmei},
  year          = {2026},
  eprint        = {2612.02337},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  doi           = {10.48550/arXiv.2612.02337},
  url           = {https://arxiv.org/abs/2612.02337}
}
```

## 开源许可（License）

本项目采用 [Apache License 2.0](../../LICENSE) 开源许可证发布。
