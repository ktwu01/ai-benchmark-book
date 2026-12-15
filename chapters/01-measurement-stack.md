# Chapter 1: Anatomy of an AI Benchmark (The Measurement Stack)

When a model card says *"Model X scores 74.2% on Benchmark Y,"* it compresses a five-layer pipeline into a single number. Changing any layer can swing the score by 5 to 25 percentage points—often more than the gap between two frontier models.

## The Five-Layer Measurement Stack

1. **Task Distribution ($D$):** The population of problems, their difficulty spread, and whether items are static, dynamic, or drawn from live production traffic.
2. **Prompt & Scaffold ($S$):** System prompt, few-shot examples, chain-of-thought budget, tool definitions, retry loops, and context management.
3. **Execution Harness ($H$):** Decoding parameters (temperature, top-$p$, max tokens), sandbox timeouts, dependency versions, and answer extraction regexes.
4. **Verifier or Judge ($V$):** Exact match, unit-test suite, formal proof checker, rubric-guided LLM judge, or human expert.
5. **Aggregation Metric ($M$):** Macro- vs. micro-average, `pass@1` vs. `pass@k`, cost-normalized accuracy, or Elo rating.

> **Core Law of Evaluation:** A reported score is never $f(\text{Model})$. It is always $f(\text{Model}, D, S, H, V, M, t)$, where $t$ is the evaluation date and version.

## Why Leaderboard Comparisons Silently Fail

In [Benchmark Radar](https://github.com/ktwu01/benchmark-radar) (v0.16.0: **3,844** catalog benchmarks; **29,891** discovery artifacts), the same benchmark name routinely appears under incompatible protocols—and aggressive **benchmaxxing** (tuning a model narrowly for one proxy) can produce bizarre side effects, such as a coding model wrapping every line in `try/except` or answering *"hi"* by searching GitHub issues:

| Drift Type | Concrete Example | Typical Impact |
|---|---|---:|
| **Subset drift** | Full SWE-bench vs. Lite vs. Verified (500 items) | 10–35 pp |
| **Harness drift** | Same model on Terminal-Bench across two harnesses (58% → 80%) | 8–25 pp |
| **Budget drift** | 4k vs. 64k thinking tokens, or `pass@1` vs. `cons@64` | 5–20 pp |
| **Extractor drift** | Strict boxed-answer parser vs. LLM equivalence grader | 2–8 pp |

## Preserve the Response Matrix, Never Silently Drop Records

An aggregate percentage discards the evidence needed to debug disagreements. Following Stanford AIMS's **Measurement Data Bank** (270 benchmarks, 8.4M items, 92.1M responses), store evaluation outputs as a **response matrix** (systems × items, with unobserved cells explicitly marked missing) and enforce three provenance rules:

- **Keep units explicit:** Benchmark records, cited papers, scored models, and item-level observations are distinct quantities—never mix them in one count.
- **Unknown stays unknown:** Missing dates, missing ceilings, or ungraded timeouts must stay visibly labeled rather than imputed or silently deleted.
- **Pin the evaluation tuple:** Ship every number with `(benchmark_version, split, scaffold_id, token_budget, verifier_version, eval_date)`. If two scores do not share a tuple, plot an explicit protocol break—never one continuous line.
