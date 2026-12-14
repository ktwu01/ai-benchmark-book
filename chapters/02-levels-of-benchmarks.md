# Chapter 2: The 13 Levels of AI Benchmarks (L0–L12)

Not all benchmarks test the same kind of intelligence. A 95% score on a trivia quiz and a 35% score on autonomous research live on completely different rungs of difficulty. Without a shared scale, teams mistake high scores on low-rung tests for general capability.

**Benchmarks' First Exam (BFE 1.0)**—developed in the [Benchmark Radar](https://github.com/ktwu01/benchmark-radar) ecosystem—places any model, agent, or system benchmark on a single 13-level rubric (**L0–L12**) defined by the **hardest ability a passing score requires**.

## The L0–L12 Capability Scale

| Band | Level | Name | Passing Score Requires | Canonical Example |
|---|---|---|---|---|
| **Closed** | **L0** | Retrieval | Finding and returning info that already exists in a source | Lookup QA |
| | **L1** | Quiz questions | Short fixed answer a non-specialist can derive in minutes | MMLU, GSM8K, LiveCodeBench |
| | **L2** | Expert questions | Fixed answer requiring domain expertise to write and solve | HLE, FrontierMath |
| **Applied** | **L3** | Real coding work | Changing code in a real repo; unit tests decide the score | SWE-bench |
| | **L4** | Long agent tasks | Many tool/environment actions over a long human-time horizon | OSWorld |
| | **L5** | Whole jobs | Complete professional deliverable from real paid work | GDPval |
| **Meta &** | **L6** | Testing the tests | Judging whether a test, grader, or claim is valid | Meta-audit tasks |
| **Research** | **L7** | Reproducing research | Replicating or rediscovering a result the evaluator holds | PaperBench |
| | **L8** | Self-improvement | Output that measurably improves an AI system over a baseline | RE-Bench, MLE-bench |
| **Unknown** | **L9** | Open problems | Verified new result nobody held at the run-start cutoff | FrontierMath Open |
| **Answer** | **L10** | Hidden facts | Prediction of a future fact scored when the world reveals it | ForecastBench |
| | **L11** | Chaotic systems | Forecast of an initial-condition-sensitive system after cutoff | Live weather |
| | **L12** | Laplace's demon | Predicting any state of the world (theoretical ceiling) | None |

## Boundary Rules That Prevent Grade Inflation

Classifying a benchmark works **top-down from L12 to L0**: assign the first level whose boundary test passes and whose evidence fields are complete.

1. **Returned answer vs. repository change (L2 → L3):** A standalone competition coding problem stays at L1–L2. L3 requires modifying code inside a real project where executing tests decides pass/fail.
2. **Cutoff discipline (L8 → L9–L11):** Nobody may hold the answer at run-start time. Scoring a model on 2020 weather data is historical replay (below L9), not L11 live forecasting.
3. **No averaging mixed suites:** A benchmark containing both L0 retrieval items and L3 repo-editing tasks must report L0 and L3 tracks separately—never one blended score.
4. **Why new benchmarks crowd L0–L2:** Closed-answer tasks are cheap to author and trivial to grade automatically. Yet the economic and scientific frontier has already moved to L3–L8—and contamination-proof evaluation ultimately demands L9–L11.
