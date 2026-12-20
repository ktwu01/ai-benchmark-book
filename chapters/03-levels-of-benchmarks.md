<!-- book-nav-start -->
[← Prev](02-validity-and-decisions.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/03-levels-of-benchmarks.md) · [Next →](04-sample-size-and-power.md)
<!-- book-nav-end -->

# Chapter 3: Benchmarks' First Exam — The 13 Levels (L0–L12)

Comparing a 96% score on a 30-second multiple-choice quiz against a 34% score on a
12-hour repository-engineering benchmark confuses two fundamentally different cognitive
demands. **[Benchmarks' First Exam (BFE 1.0)](https://benchmarkfirstexam.com)** (Wu &
Shang, 2026, [arXiv:2612.02337](https://arxiv.org/abs/2612.02337);
[Levels of Benchmarks](https://benchmark-radar.org/blog/levels-of-benchmarks/))
establishes a 13-level scale (**L0–L12**) across four bands, classifying every benchmark
by the **hardest capability a passing score requires** under ten explicit boundary
tests.

## The L0–L12 Capability Scale and Full `v0.16.0` Census

Evaluated across the frozen `Benchmark Radar v0.16.0` archive (**33,735** total records:
**29,891** discovery records across **41** discovery sources and **3,844** catalog
benchmarks across **6** leaderboards and registries), BFE identified **10,271** newly
announced discovery benchmarks (**2,555** levelled, **7,106**`unclassified` due to
insufficient abstract disclosure, **610**`meta-evaluation` indices) plus **2,076**
levelled catalog benchmarks—yielding **4,631** levelled benchmark records (**4,525**
after exact-ID deduplication):

| Band | Level | Official Name | Passing Score Requires | Canonical Examples | Census (New / Cat.) |
|---|---|---|---|---|---:|
| **1. Exam** | **L0** | Retrieval | Locate and return facts already present in a source | `SimpleQA`, `DocVQA`, `MRCR` | 223 / 116 |
| *(Single Known* | **L1** | Quiz questions | Short fixed answer derivable in minutes (87%–97% top) | `MMLU`, `GSM8K`, `HumanEval` | 1,373 / 1,735 |
| *Answer)* | **L2** | Expert-level questions | Fixed answer requiring specialist expertise (~50% top) | `Humanity's Last Exam`, `FrontierMath` | 295 / 25 |
| **2. Work in** | **L3** | Real coding work | Modify real repositories; executable tests decide score | `SWE-bench`, `SWE-bench Verified` | 229 / 51 |
| **Environments** | **L4** | Long agent tasks | Multi-hour tool/environment execution toward a goal | `Terminal-Bench`, `OSWorld` | 152 / 103 |
| *(L3–L5)* | **L5** | Whole jobs | End-to-end paid professional work deliverable | `GDPval`, Mercor Benchmark Map | 91 / 7 |
| **3. Meta &** | **L6** | Testing the tests | Audit whether a test, grader, or claim holds up | `HELM`, `LMArena`, Desai et al. | 64 / 18 |
| **Known-Result** | **L7** | Reproducing research | Replicate (named) or rediscover (hidden) known science | `PaperBench`, `ResearchClawBench` | 33 / 8 |
| **Research** | **L8** | Self-improvement | Measurably improve an AI system over a given baseline | `RE-Bench`, `MLE-bench` | 94 / 13 |
| **4. Unknown** | **L9** | Open problems | Verified solution to a problem unsolved at run start | `Formal Conjectures`, `FrontierMath Open` | 0 / 0 |
| **Answers** | **L10** | Hidden facts | Live prediction scored after reality resolves post-cutoff | `LiveMacroEval`, `ForecastBench` | 1 / 0 |
| *(L9–L12)* | **L11** | Chaotic systems | Post-cutoff forecast of initial-condition-sensitive systems | Live atmospheric/turbulence forecast | 0 / 0 |
| | **L12** | Laplace's demon | Predict any arbitrary state of the physical world | Theoretical upper ceiling (none) | 0 / 0 |

## Five Structural Findings from the Census & Model-Card Quadrant

1. **Overwhelming Concentration in L0–L2 Exams (and the 75% Disclosure Deficit):** **74.0%** of levelled new discovery benchmarks (`1,891/2,555`), **90.4%** of levelled catalog benchmarks (`1,876/2,076`), and **81.1%** of deduplicated levelled benchmarks sit in L0–L2 single-answer exams. Worse, **75%** of new benchmark releases (`7,106` unclassified + `610` meta-eval out of `10,271`) fail to specify their task mechanics, environment, pre-run evaluator knowledge, or verifier clearly enough in their abstracts to be levelled at all.
2. **What Frontier Labs Actually Report (`v0.18.0` Model-Card Quadrant):** Auditing **121** frontier model cards across **18** organizations ([Radar `/bfe/`](https://benchmark-radar.org/bfe/)) surfaced **210** benchmarks cited in $\ge 2$ cards (**1,759** mentions; **169** levelled, **33** unclassified, **8** meta-evaluation). Even on flagship release cards, **59.8%** (`101/169`) of levelled benchmarks remain L0–L2 exams, while only **2** benchmarks reach L9+ (`ForecastBench` and `Prophet Arena`, both L10, appearing on 2 cards each from **1 of 18** organizations).
3. **Toy vs. Repository & Whole-Job Gaps (L1/L2 → L3–L5):** New benchmarks are migrating toward interactive work (**18.5%** in L3–L5 vs. **7.8%** in historical catalogs) for good reason: Rahman, Khatoonabadi, & Shihab (2025, `arXiv:2510.26130`) showed identical models scoring **84%–89%** on standalone coding puzzles (L1–L2) plunge to **25%–34%** on real multi-file repositories (L3). At **L4**, METR's Q4 2026 horizon update estimates frontier agents complete 50% of tasks taking human specialists **~40 hours** (95% CI: **13 to 2,645 hours**); at **L5**, Mercor's Benchmark Map estimates **~90% of US working hours** still lack direct benchmark coverage.
4. **Known-Result Research (L7) vs. Truly Unknown Answers (L9–L11):** Within **L7**, BFE distinguishes *replication* when the target paper is named (`PaperBench`, `arXiv:2504.01848`) from *target-paper-level rediscovery* when the target paper is withheld while literature and raw data are supplied (`ResearchClawBench`, Xu et al., [arXiv:2606.07591](https://arxiv.org/abs/2606.07591), 40 tasks across 10 scientific domains). Yet in both cases, *the evaluator already holds the published answer*. Crossing into **L9–L11** requires strict evidence fields: a frozen run-start timestamp plus either a prior-art novelty check (L9) or an external future world resolution event (L10–L11). Scoring `WeatherBench 2` on 2020 ERA5 reanalysis data is historical replay, not L11; across all **4,631** levelled census records, only **1** (`LiveMacroEval`, L10) genuinely tested unknown answers.
5. **Classifier Humility & Multi-Labeller Audit:** Automated levelling is itself an L6 measurement problem. Benchmark Radar retired its early regex level classifier (`kw_bench.py` v0.1) after manual audits caught 11 and 7 misclassifications, and BFE audited its own LLM labeller via a blind **1,500-record** second-model check (`1,200` discovery + `300` catalog; [All Benchmarks Are Wrong](https://benchmark-radar.org/blog/all-benchmarks-are-wrong-some-are-useful/)). Binary benchmark detection agreed **88%**, exact-level agreement across **570** shared benchmarks was **$\kappa = 0.19$** because one model abstained far more conservatively (`87/603` vs. `232/664` levelled), and broad-band agreement across the **55** doubly-levelled records reached **87% ($\kappa = 0.66$)** with zero items placed at L9+. A separate 100-record audit downgraded sampled L7–L8 items to L2 or L4—underscoring why neither automated set should be treated as ground truth before full-paper human audit, and why mixed-level suites must always report per-level sub-tracks separately.
