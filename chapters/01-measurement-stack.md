# Chapter 1: Anatomy of an AI Benchmark (The Measurement Stack)

When a model card says *"Model X scores 74.2% on Benchmark Y,"* it compresses a five-layer pipeline into a single number. Changing any layer can swing the score by 5 to 20 percentage points—often more than the gap between two frontier models.

## The Five-Layer Measurement Stack

1. **Task Distribution ($D$):** The population of problems, their difficulty spread, and whether items are static, dynamic, or drawn from live production traffic.
2. **Prompt & Scaffold ($S$):** System prompt, few-shot examples, chain-of-thought budget, tool definitions, retry loops, and context management.
3. **Execution Harness ($H$):** Decoding parameters (temperature, top-$p$, max tokens), sandbox timeouts, dependency versions, and answer extraction regexes.
4. **Verifier or Judge ($V$):** Exact match, unit-test suite, formal proof checker, rubric-guided LLM judge, or human expert.
5. **Aggregation Metric ($M$):** Macro-average vs. micro-average, `pass@1` vs. `pass@k`, cost-normalized accuracy, or Elo rating.

> **Core Law of Evaluation:** A reported score is never $f(\text{Model})$. It is always $f(\text{Model}, D, S, H, V, M, t)$, where $t$ is the evaluation date and version.

## Why Leaderboard Comparisons Silently Fail

In [Benchmark Radar](https://github.com/ktwu01/benchmark-radar) (v0.16.0: **3,844** catalog benchmark records across 7 sources; **29,891** discovery artifacts across 41 sources), the same benchmark name frequently appears with incompatible protocols:

| Drift Type | Concrete Example | Typical Impact |
|---|---|---:|
| **Subset drift** | Full SWE-bench vs. Lite vs. Verified (500 items) | 10–35 pp |
| **Scaffold drift** | Zero-shot prompt vs. agentic retry loop with tools | 8–25 pp |
| **Budget drift** | 4k vs. 64k thinking tokens, or `pass@1` vs. `cons@64` | 5–20 pp |
| **Extractor drift** | Strict boxed-answer parser vs. LLM equivalence grader | 2–8 pp |

## Full-Corpus Provenance: Never Silently Drop Records

A subtle failure mode in evaluation engineering is **silent filtering**: dropping benchmarks without scores, items that time out, or records with missing metadata before computing summary statistics.

Three provenance rules prevent silent distortion:
- **Keep units explicit:** Benchmark records, cited papers, scored models, and individual score observations are distinct quantities—never mix them in one count.
- **Unknown stays unknown:** Missing dates, missing ceilings, or ungraded timeouts must remain visibly labeled rather than imputed or silently deleted.
- **Pin the evaluation tuple:** Every reported number must ship with `(benchmark_version, split, scaffold_id, token_budget, verifier_version, eval_date)`. If two scores do not share a tuple, plot them with an explicit protocol break—never as one continuous line.
