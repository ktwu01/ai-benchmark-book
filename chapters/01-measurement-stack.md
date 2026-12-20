<!-- book-nav-start -->
[← Prev](00-preface.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/01-measurement-stack.md) · [Next →](02-validity-and-decisions.md)
<!-- book-nav-end -->

# Chapter 1: Anatomy of an AI Benchmark (The Measurement Stack)

When a technical report announces *"Model X scores 74.2% on Benchmark Y,"* it collapses
a five-stage experimental apparatus into a scalar. Altering any stage while holding
model weights frozen routinely shifts the reported number by **5 to 35 percentage
points**—dwarfing the 1.5-point gap separating frontier releases.

## The Five-Layer Measurement Stack

1. **Task Distribution ($D$):** The population of items, difficulty curvature, domain sampling, and split discipline (static file, programmatic variant generator, rolling post-cutoff harvest, or live production trace).
2. **Prompt & Scaffold ($S$):** System instructions, few-shot exemplars, chain-of-thought or extended-thinking budget, tool schemas, subagent routing, retry policies, and context-compaction loops.
3. **Execution Harness ($H$):** Decoding hyperparameters (temperature, top-$p$, max generation tokens), container images, dependency lockfiles, wall-clock/step timeouts, stop-signal semantics, and answer-extraction parsers.
4. **Verifier or Judge ($V$):** Exact string normalizer, executable test suite, formal kernel checker (Lean 4), pairwise arena voter, or rubric-guided `LLM-as-a-Judge`.
5. **Aggregation Metric ($M$):** Micro- vs. macro-average across domains, `pass@1` vs. majority vote (`cons@64`) vs. `pass^k`, Brier score, Elo rating, or dollar/latency-normalized accuracy.

> **First Law of Benchmark Systems:** A score is never a unary property $f(\text{Model})$. Every published reading is a seven-tuple realization $f(\text{Model}, D, S, H, V, M, t)$, where $t$ records the exact evaluation timestamp and corpus revision.

## How Unpinned Protocols Silently Corrupt Leaderboards

Across public model cards audited in
[Benchmark Radar](https://arxiv.org/abs/2609.11115), identical benchmark labels
routinely mask incompatible instruments. When teams optimize directly for an unpinned
proxy (**benchmaxxing**), models learn brittle surface reflexes instead of underlying
competence:

| Protocol Drift Mode | Documented Frontier Failure | Typical Swing |
|---|---|---:|
| **Subset / version drift** | Full `SWE-bench` (2,294) vs. `Lite` (300) vs. `Verified` (500) vs. `Pro`; or `AIME 2024` vs. `2026` | 10–35 pp |
| **Harness / scaffold drift** | Identical model weights on `Terminal-Bench` jumping **58% → 80%** (+22 pp) by swapping harness alone ([Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)) | 8–25 pp |
| **Inference budget drift** | 4K vs. 163,840 max thinking tokens, Python interpreter access, or `pass@1` vs. `cons@64` | 5–20 pp |
| **Parser / judge drift** | Strict `\boxed{}` regex extractor vs. lenient LLM equivalence judge (`GPT-5.2` vs. `GPT-5.5` judge) | 2–8 pp |

## Population Invariants and the Silence Rule

Aggregating evaluation metadata at scale fails whenever pipelines conflate distinct
entities or average across unverified setups. Benchmark Radar
([arXiv:2609.11115](https://arxiv.org/abs/2609.11115)) enforces two structural
invariants across its `2026-12-20` live corpus:

1. **Two Strictly Disjoint Populations (Never Summed):**
   - **Population A — Daily Discovery Corpus:** Tracks newly released or updated papers, repositories, and datasets across **42** public discovery sources (18 direct connectors + 24 first-party research/engineering feeds), linking **74,094** cumulative observations across **144** daily snapshots into **38,904** distinct discovery artifact entities via exact identifiers only (DOI, Zenodo concept-DOI, arXiv ID, OpenReview ID, GitHub `owner/repo`, Hugging Face `kind:owner/name`—never fuzzy title matching). Because missing a real benchmark is worse than flagging noise, priority scoring (`0–100`) governs recommendation badges rather than deletion, and agentic tagging uses a calibrated 15-token proximity rule (raising recall from **21.7%** to **95.0%** at **75.0%** precision; two-annotator $\kappa = 0.888$).
   - **Population B — Shared Benchmark Catalog:** Maintains one immutable record per `(source, source_benchmark_id)` across **8** catalog sources (**4,530** benchmark records; **15,961** active protocol-tagged score rows across **1,201** models from **113** organizations). Reviewed identity links (**60**`equivalent` and **10**`variants` groups) cross-reference pages without collapsing provenance.

2. **The Silence Rule (Provenance Over Fake Precision):** Source audits expose stark heterogeneity across aggregators. Third-party runner `Artificial Analysis` supplies **7,050** standardized evaluations across **25** tracked indices (**595** scored models), and `OpenCompass Hub` links **96%** of its **461** records to papers and **92%** to GitHub. By contrast, crawling `LLM Stats` (**687** benchmarks, **5,544** scores) revealed **0%** paper or repo links, `verified=False` across 100% of rows, **97.6%** (`5,410/5,544`) self-reported scores, and 5 impossible values exceeding declared `max_score` (e.g., `vending-bench-2` reporting `8017.59` against `max_score=1.0`). Under the **silence rule**, scores are partitioned by reporting source and exact protocol string—never averaged across incompatible setups, and missing fields remain explicitly unknown rather than imputed.

## Store the Item-Level Response Matrix

A scalar mean destroys the per-item covariance required for statistical bug-hunting,
paired testing, and psychometric modeling. Following Stanford AIMS's **Measurement Data
Bank** (**270** benchmarks, **~8.4 million** items, **92.1 million** item-level
responses;
[Why AI Benchmarks Are Broken](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/)),
evaluation pipelines must persist the full **response
matrix**$R \in \{0, 1, \text{NA}\}^{S \times I}$:

- **System configuration is the row key:** Changing `{model, version, harness, reasoning_effort, toolset, access_date}` creates a new row; changing the grader or rubric creates a distinct item ID.
- **Unobserved cells are `NA`, never `0`:** Timeouts, harness crashes, and unevaluated splits must retain distinct structured codes rather than silently shrinking denominators or zero-filling unobserved tasks.
- **Plot protocol breaks explicitly:** Whenever two historical points differ in `(instrument, split, scaffold, budget, verifier)`, render a discontinuous break rather than connecting them with one trend line.
