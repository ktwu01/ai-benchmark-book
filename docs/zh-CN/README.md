# 从零到一理解 AI Benchmark：定量分析、能力分级与评测设计

[![CI](https://github.com/ktwu01/ai-benchmark-book/actions/workflows/ci.yml/badge.svg)](https://github.com/ktwu01/ai-benchmark-book/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](../../LICENSE)
[![Stars](https://img.shields.io/github/stars/ktwu01/ai-benchmark-book?style=social)](https://github.com/ktwu01/ai-benchmark-book)

[English](../../README.md) · **简体中文** ← 当前 · [贡献新语言翻译](../i18n-guide.md)

> [!TIP]
> **在线阅读与本地复现（v0.2.0，共 15 章）**
> - 在线电子书（多语言）：[ai-benchmark-book.com/zh-CN/](https://ai-benchmark-book.com/zh-CN/)（[English Online Web Book](https://ai-benchmark-book.com/)）
> - 整书 PDF 下载：[简体中文 PDF (`AI-Benchmark-Book-zh-CN.pdf`)](../../AI-Benchmark-Book-zh-CN.pdf) · [English PDF (`AI-Benchmark-Book.pdf`)](../../AI-Benchmark-Book.pdf)
> - arXiv LaTeX 源码：`arxiv/`（Benchmark Radar `arXiv:2609.11115` 与 Benchmarks' First Exam `arXiv:2612.02337` 的标准引用条目见 [`CITATIONS.bib`](../../CITATIONS.bib)）
> - 在 GitHub 上阅读 Markdown：[简体中文版章节 (`book-zh/`)](../../book-zh/00-preface.md) · [English Chapters (`chapters/`)](../../chapters/00-preface.md)
> - 定量计算器：[`calculations/calc.py`](../../calculations/calc.py) 只依赖 Python 3.10+ 标准库，可复现全书所有数值计算表。

本书是一部开源技术专著。它从第一性原理出发，分析 AI benchmark 的工作方式和失效原因，并说明如何设计评测集、执行外壳（harness）和生产评测飞轮，使它们能长期使用，并能应对针对性的对抗优化。

AI 模型发布时通常附带对比分数的柱状图。以下数据说明，这些分数需要谨慎解读：

- 在只有 300 道题的 benchmark 上领先 2 个百分点，这一差距在统计上无法与随机噪声区分。
- 静态 benchmark 的中位半衰期下降了 **75%**，从 15.0 个月降到 3.8 个月。
- 自行编写 Lean 4 形式化规约的 Agent，在 **19.6%–25.5%** 的任务上漏写了关键约束条款，但它对自己写出的定理证明通过率为 100%。
- 未经校准的 LLM 裁判会把弱模型的分数抬高 **+21.9 个百分点**。
- 在新发布且已定级的 benchmark 中，**74.0%** 停留在只有单一已知答案的考试式答题（L0–L2）；在目录类 benchmark 中，这一比例为 **90.4%**。

本书参考了 [*ai-infra-book*](https://github.com/bojieli/ai-infra-book) 和 [*ai-agent-book*](https://github.com/bojieli/ai-agent-book) 等从第一性原理出发的系统工程专著。全书以概率论、心理测量学、对抗性系统工程，以及两个开源姊妹项目的大规模实证数据为基础，推导现代 AI 评测的架构。这两个项目是：

- **[Benchmark Radar](https://benchmark-radar.org)**（[arXiv:2609.11115](https://arxiv.org/abs/2609.11115)；[GitHub](https://github.com/ktwu01/benchmark-radar)；[Hugging Face](https://huggingface.co/datasets/ktwu01/benchmark-radar)）。它把统计口径不同的两个总体分开统计（`2026-12-20` 实时语料库）：
  - **每日发现语料库（Daily Discovery Corpus）：** 收录 **38,904** 个去重后的发现实体（来自 **42** 个公开数据源的 **144** 个每日快照，共采集 **74,094** 条观测证据）。
  - **共享 Benchmark 目录（Shared Benchmark Catalog）：** 从 **8** 个目录源整理出 **4,530** 条规范化 benchmark 记录（包含 **113** 家机构的 **1,201** 个模型的 **15,961** 条有效数值分数观测，每条都带有评测协议标签）。
- **[Benchmarks' First Exam (BFE 1.1)](https://benchmarkfirstexam.com)**（[arXiv:2612.02337](https://arxiv.org/abs/2612.02337)；[GitHub](https://github.com/ktwu01/benchmark-first-exam)；[Radar `/bfe/`](https://benchmark-radar.org/bfe/)）。这是一套包含 13 个能力等级的评测标尺（**L0–L12**，从检索到提出新问题）。它已在两组数据上完成系统审计：一是冻结版 `Benchmark Radar v0.16.0`（共 **33,735** 条记录，其中 **29,891** 条发现记录来自 **41** 个发现源，**3,844** 条目录 benchmark 来自 **6** 个榜单和注册表；合计产出 **4,631** 条已定级记录，去重后为 **4,525** 条）；二是来自 **18** 家机构的 **121** 份前沿模型发布卡（`v0.18.0`）。

## 全书目录（共 15 章）

| # | 章节 | 核心问题与定量工具 |
|---:|---|---|
| 00 | [序言：所有基准都是错的，但有些有用](../../book-zh/00-preface.md) | 能力上限（L0–L12）和上限之下的构念效度，如何决定哪些 benchmark 有用？ |
| 01 | [第 1 章：AI Benchmark 的解剖结构（五层测量栈）](../../book-zh/01-measurement-stack.md) | 为什么每个分数都由七元组 $f(\text{Model}, D, S, H, V, M, t)$ 决定？Radar 的*沉默法则*如何防止聚合时混入不可比的分数？ |
| 02 | [第 2 章：效度、基线与重尾部署决策](../../book-zh/02-validity-and-decisions.md) | 在重尾损失下，为什么适合指导研发方向的评测（指南针）不能直接作为上线许可（证书）？ |
| 03 | [第 3 章：Benchmarks' First Exam —— AI Benchmark 的 13 个等级（L0–L12）](../../book-zh/03-levels-of-benchmarks.md) | 得到及格分需要的最难能力是什么？为什么 **4,631** 条定级记录中只有 **1** 条达到 L9+？ |
| 04 | [第 4 章：样本量、心理测量学与统计检验力](../../book-zh/04-sample-size-and-power.md) | 配对 McNemar 检验（样本量缩减 2.7×）、IRT 和 Clopper-Pearson 上界（`0/1000 → ≤0.30%`）如何决定样本规模？ |
| 05 | [第 5 章：随机性、pass@k 与 pass^k，以及成本—延迟前沿](../../book-zh/05-stochasticity-and-cost.md) | `pass@k` 与 `pass^k` 的差异、每任务 `$105–$234/task` 的费用，以及 Warp 的成本—准确率—延迟权衡，如何改变排名？ |
| 06 | [第 6 章：饱和、剩余空间与 Benchmark 半衰期](../../book-zh/06-saturation-and-half-life.md) | 中位半衰期为什么从 `15.0 → 3.8` 个月下降？为什么 **8 个接近满分的榜首记录中没有一个（0/8）**能在相同协议下于不同日期复现？ |
| 07 | [第 7 章：数据污染、题目记忆与 Benchmaxxing](../../book-zh/07-contamination-and-leakage.md) | `Putnam-AXIOM` 动态变体、思维链中承认认出题目的表述，以及滚动私有划分，如何检测题目记忆与 *benchmaxxing*？ |
| 08 | [第 8 章：验证器、规约归属与裁判校准](../../book-zh/08-verifiers-and-judges.md) | `VeriBench` 的自编规约漏洞、`ESM-Bench` 的正则假阳性、Rogan-Gladen 偏差和 `CertJudge` 说明了评分器的哪些失效方式？ |
| 09 | [第 9 章：Agent 外壳、脚手架敏感性与泥泞仿真](../../book-zh/09-agentic-harnesses.md) | 零信任容器如何阻止 Lean 内核作弊、对 `ASI-Bench` 的方法指导做消融，并运行多角色协同的泥泞仿真？ |
| 10 | [第 10 章：前沿任务构建与“大 Bench”经济学](../../book-zh/10-authoring-and-economics.md) | 如何按 `Find → Cut → Build → Run` 构建前沿任务？单题 `$1,000–$2,000/item` 的“大 Bench”产业有怎样的经济结构？ |
| 11 | [第 11 章：生产级评测飞轮、轨迹湖与私有后训练](../../book-zh/11-production-flywheels.md) | 为什么工具调用占 96.7% 的轨迹按 $O(T^2)$ 增长？树状前缀压缩如何把存储压缩 `~113×–217×`？`500M–4B` 的私有小模型如何超过前沿大模型？ |
| 12 | [第 12 章：可扩展监督、溯源审计与人类理解力](../../book-zh/12-human-oversight-and-provenance.md) | 为什么 Git `Co-Authored-By` 尾注漏掉了 **97.4%** 的 Agent 提交？如何估计静默伪证书的风险上限？ |
| 13 | [第 13 章：设计清单、动态治理与参考文献](../../book-zh/13-design-checklist.md) | 一项能长期使用的 v1.0 benchmark 需要通过哪 14 项发布门禁？IRT 错题分诊（`84%` 精确率）如何工作？核心一手文献有哪些？ |
| 14 | [第 14 章：什么题值得刷？如何评测 Benchmark](../../book-zh/14-benchmarking-benchmarks.md) | 一套评测选对了工具，为什么还可能不值得买？ |

## 配套零依赖定量计算工具（`calculations/calc.py`）

[`calculations/calc.py`](../../calculations/README.md) 只依赖 **Python 3.10+ 标准库**，不需要安装第三方包：

```bash
git clone https://github.com/ktwu01/ai-benchmark-book.git
cd ai-benchmark-book

# 复现全书 15 章的所有数值计算表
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

# 第 8 章与第 12 章：规约归属导致的分数虚高幅度，以及人类监督后的残余静默伪证书率
python3 calculations/calc.py spec-gap --self-pass 1.00 --omit-rate 0.255 --oversight-recall 0.50

# 第 11 章：轨迹重发导致的 O(T^2) 存储增长，与 O(T) 树状前缀打包的对比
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

如果本书、书中的定量公式或配套计算器对您的研究或评测工作有帮助，请引用本书和 **Benchmark Radar**（`arXiv:2609.11115`）。使用 L0–L12 能力等级时，请同时引用 **Benchmarks' First Exam**（`arXiv:2612.02337`）。完整的 BibTeX 条目见 [`CITATIONS.bib`](../../CITATIONS.bib)，机器可读的元数据见 [`CITATION.cff`](../../CITATION.cff)：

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

本项目以 [Apache License 2.0](../../LICENSE) 许可证发布。
