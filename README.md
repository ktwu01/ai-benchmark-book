# Understanding AI Benchmarks: Quantitative Analysis and Evaluation Design

[![CI](https://github.com/ktwu01/ai-benchmark-book/actions/workflows/ci.yml/badge.svg)](https://github.com/ktwu01/ai-benchmark-book/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/ktwu01/ai-benchmark-book?style=social)](https://github.com/ktwu01/ai-benchmark-book)

**English** ← current · [简体中文](docs/zh-CN/README.md) · [Add a Translation](docs/i18n-guide.md)

> [!TIP]
> **Read & Reproduce (v0.2.0 — 15-Chapter Quantitative Monograph)**
> - **Online Multi-Language Web Book**: [ai-benchmark-book.com](https://ai-benchmark-book.com/) ([简体中文在线阅读](https://ai-benchmark-book.com/zh-CN/))
> - **Compiled Book PDFs**: [English PDF (`AI-Benchmark-Book.pdf`)](AI-Benchmark-Book.pdf) · [简体中文 PDF (`AI-Benchmark-Book-zh-CN.pdf`)](AI-Benchmark-Book-zh-CN.pdf)
> - **arXiv LaTeX Monograph**: `arxiv/` (see [`CITATIONS.bib`](CITATIONS.bib) for Benchmark Radar `arXiv:2609.11115` and Benchmarks' First Exam `arXiv:2612.02337`)
> - **Read Markdown on GitHub**: [English Chapters (`chapters/`)](chapters/00-preface.md) · [简体中文版 (`book-zh/`)](book-zh/00-preface.md)
> - **Zero-Dependency Calculators**: Pure Python 3.10+ stdlib tools in [`calculations/calc.py`](calculations/calc.py) reproduce every numerical table in the book.

An authoritative, zero-fluff open-source monograph on how AI benchmarks work, why they break, and how to engineer evaluations, harnesses, and production trace flywheels that endure.

Every major AI release arrives with a bar chart—yet a 2-point lead on a 300-item benchmark is statistically indistinguishable from coin-flip noise, median static benchmark half-life has collapsed **75% from 15.0 to 3.8 months**, agents writing their own Lean 4 specifications omit required clauses on **19.6%–25.5%** of tasks while proving 100% of their own theorems, uncalibrated LLM judges inflate weak models by **+21.9 percentage points**, and **74.0%** of newly released levelled benchmarks (**90.4%** of catalog benchmarks) still test single-answer exams (L0–L2).

Inspired by first-principles systems monographs such as [*ai-infra-book*](https://github.com/bojieli/ai-infra-book) and [*ai-agent-book*](https://github.com/bojieli/ai-agent-book), this book derives evaluation architecture from probability, psychometrics, adversarial systems engineering, and empirical data from two open companions:

- **[Benchmark Radar](https://benchmark-radar.org)** ([arXiv:2609.11115](https://arxiv.org/abs/2609.11115); [GitHub](https://github.com/ktwu01/benchmark-radar); [Hugging Face](https://huggingface.co/datasets/ktwu01/benchmark-radar)) — Maintaining two strictly separated populations (`2026-12-20` live corpus):
  - **Daily Discovery Corpus:** **38,904** distinct discovery artifact entities (**74,094** cumulative observations across **144** daily snapshots from **42** public discovery sources).
  - **Shared Benchmark Catalog:** **4,530** canonical benchmark records across **8** catalog sources (**15,961** active protocol-tagged numeric score observations across **1,201** distinct models from **113** organizations).
- **[Benchmarks' First Exam (BFE 1.1)](https://benchmarkfirstexam.com)** ([arXiv:2612.02337](https://arxiv.org/abs/2612.02337); [GitHub](https://github.com/ktwu01/benchmark-first-exam); [Radar `/bfe/`](https://benchmark-radar.org/bfe/)) — The 13-level capability rubric (**L0–L12**, from retrieval to problem formulation) audited across `Benchmark Radar v0.16.0` (**33,735** frozen records: **29,891** discovery records across **41** discovery sources and **3,844** catalog benchmarks across **6** leaderboards and registries, yielding **4,631** levelled benchmark records / **4,525** deduplicated) plus **121** frontier model cards across **18** organizations (`v0.18.0`).

## Table of Contents (15 Chapters)

| # | Chapter | Core Question & Primary Instruments |
|---:|---|---|
| 00 | [Preface: All Benchmarks Are Wrong, Some Are Useful](chapters/00-preface.md) | Why do capability ceilings (L0–L12) and under-ceiling construct validity separate useful rulers from broken ones? |
| 01 | [Chapter 1: Anatomy of an AI Benchmark (The Measurement Stack)](chapters/01-measurement-stack.md) | Why is every score $f(\text{Model}, D, S, H, V, M, t)$, and how does Radar's *silence rule* prevent aggregator corruption? |
| 02 | [Chapter 2: Validity, Baselines, and Heavy-Tailed Decisions](chapters/02-validity-and-decisions.md) | Why can a reliable R&D *compass* fail as a deployment *certificate* under heavy-tailed loss skewness? |
| 03 | [Chapter 3: Benchmarks' First Exam — The 13 Levels (L0–L12)](chapters/03-levels-of-benchmarks.md) | What hardest ability does a passing score require, and why does only **1 of 4,631** levelled records reach L9+? |
| 04 | [Chapter 4: Sample Size, Psychometrics, and Statistical Power](chapters/04-sample-size-and-power.md) | How do paired McNemar tests (2.7× speedup), IRT, and Clopper-Pearson bounds (`0/1000 → ≤0.30%`) govern sample size? |
| 05 | [Chapter 5: Stochasticity, pass@k vs. pass^k, and Cost-Latency Frontiers](chapters/05-stochasticity-and-cost.md) | How do `pass@k` vs. `pass^k`, `$105–$234/task` budgets, and Warp's cost–accuracy–latency trilemma reshape rankings? |
| 06 | [Chapter 6: Saturation, Headroom, and Benchmark Half-Life](chapters/06-saturation-and-half-life.md) | Why did median half-life drop `15.0 → 3.8 mo`, and why do **0 of 8** near-ceiling headline scores repeat under fixed protocols? |
| 07 | [Chapter 7: Contamination, Memorization, and Benchmaxxing](chapters/07-contamination-and-leakage.md) | How do `Putnam-AXIOM` variants, CoT test recognition, and rolling/private splits expose memorization and *benchmaxxing*? |
| 08 | [Chapter 8: Verifiers, Specification Authorship, and Judge Calibration](chapters/08-verifiers-and-judges.md) | How do `VeriBench` self-authored specs, `ESM-Bench` regex false passes, Rogan-Gladen bias, and `CertJudge` break graders? |
| 09 | [Chapter 9: Agentic Harnesses, Scaffolds, and Muddy Simulations](chapters/09-agentic-harnesses.md) | How do zero-trust containers stop Lean kernel exploits, ablate `ASI-Bench` guidance, and run muddy multi-actor simulations? |
| 10 | [Chapter 10: Authoring Frontier Tasks & The Big Bench Economy](chapters/10-authoring-and-economics.md) | How do you author frontier tasks via `Find → Cut → Build → Run` while navigating `$1,000–$2,000/item` Big Bench economics? |
| 11 | [Chapter 11: Production Eval Flywheels, Trace Lakes, and Local Post-Training](chapters/11-production-flywheels.md) | Why do 96.7%-tool traces blow up $O(T^2)$, how does tree packing achieve `~113×–217×` compression, and why do `500M–4B` log-trained models win? |
| 12 | [Chapter 12: Scalable Oversight, Provenance, and Human Understanding](chapters/12-human-oversight-and-provenance.md) | Why do Git `Co-Authored-By` trailers miss **97.4%** of agent-note commits, and how do we bound silent false certificates? |
| 13 | [Chapter 13: Design Checklist, Living Governance, and References](chapters/13-design-checklist.md) | What 14 release gates, IRT bug-triage loops (`84%` precision), and primary citations anchor a durable v1.0 benchmark? |
| 14 | [Chapter 14: Which Benchmarks Are Worth Running?](chapters/14-benchmarking-benchmarks.md) | Can a benchmark pick the better tool and still cost more than it saves? |

## Companion Quantitative Calculators (`calculations/calc.py`)

[`calculations/calc.py`](calculations/README.md) requires only **Python 3.10+ standard library** (zero third-party dependencies):

```bash
git clone https://github.com/ktwu01/ai-benchmark-book.git
cd ai-benchmark-book

# Reproduce every worked numerical table across all 15 chapters
python3 calculations/calc.py book-examples

# Ch. 4: Paired McNemar vs. unpaired sample size (70% vs 73%, d=0.15 -> 2.7x reduction)
python3 calculations/calc.py power --p1 0.70 --p2 0.73 --discordance 0.15

# Ch. 4: Exact Clopper-Pearson 95% upper bound (0 severe failures in 1,000 trials -> 0.30%)
python3 calculations/calc.py rare-failure --n 1000 --failures 0

# Ch. 5: Verifier-assisted capability (pass@k) vs. autonomous reliability (pass^k)
python3 calculations/calc.py passk --n 16 --c 8 --k 4

# Ch. 6: Defect-adjusted ceiling C_eff = 1 - d and remaining headroom
python3 calculations/calc.py defect-ceiling --defect-rate 0.15 --observed 0.75

# Ch. 8: Rogan-Gladen sensitivity/specificity bias correction for LLM-as-a-Judge
python3 calculations/calc.py judge --p-obs 0.45 --q1 0.95 --q0 0.70

# Ch. 8 & 12: Specification authorship inflation & post-oversight silent false-certificate rate
python3 calculations/calc.py spec-gap --self-pass 1.00 --omit-rate 0.255 --oversight-recall 0.50

# Ch. 11: Quadratic O(T^2) trace resending vs. O(T) tree-aware prefix packing
python3 calculations/calc.py trace-bloat --turns 281 --avg-turn-kb 10 --reuse-ratio 0.882 --pack-overhead 0.10
```

## Local Build & Verification

```bash
# Run unit tests across all 10 calculator subcommands and chapter structure
python3 -m unittest discover -s tests -v

# Rebuild AI-Benchmark-Book.pdf from chapters/*.md (requires WeasyPrint)
python3 scripts/build_pdf.py
```

## Citation

If this monograph, its formulas, or its companion calculators support your research or evaluation engineering, please cite this book alongside **Benchmark Radar** (`arXiv:2609.11115`) and—when using the L0–L12 capability levels—**Benchmarks' First Exam** (`arXiv:2612.02337`). Full BibTeX entries are provided in [`CITATIONS.bib`](CITATIONS.bib) and machine-readable metadata in [`CITATION.cff`](CITATION.cff):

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

## License

Licensed under the [Apache License 2.0](LICENSE).
