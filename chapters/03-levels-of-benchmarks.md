# Chapter 3: The 13 Levels of AI Benchmarks (L0–L12)

Not all benchmarks test the same kind of intelligence. A 95% score on a 30-second quiz and a 35% score on a 40-hour agent task live on completely different rungs. **Benchmarks' First Exam (BFE 1.0)**—built on [Benchmark Radar](https://github.com/ktwu01/benchmark-radar)—places any benchmark on a 13-level rubric (**L0–L12**) defined by the **hardest ability a passing score requires**.

## The L0–L12 Capability Scale & Empirical Census

Across **4,631** levelled benchmark records (2,555 new + 2,076 catalog from Benchmark Radar v0.16.0), most evaluation still crowds the bottom rungs:

| Band | Level | Name | Passing Score Requires | Canonical Example | Census (New / Cat.) |
|---|---|---|---|---|---:|
| **Closed** | **L0** | Retrieval | Return info already in a source | SimpleQA, DocVQA | 223 / 116 |
| | **L1** | Quiz questions | Short fixed answer (solved: 87–97%) | MMLU, GSM8K, HumanEval | 1,373 / 1,735 |
| | **L2** | Expert questions | Fixed answer stumping PhDs (~50% now) | HLE, FrontierMath | 295 / 25 |
| **Applied** | **L3** | Real coding work | Edit real repos; tests decide score | SWE-bench | 229 / 51 |
| | **L4** | Long agent tasks | Multi-hour tool use toward a goal | OSWorld, Terminal-Bench | 152 / 103 |
| | **L5** | Whole jobs | Paid end-to-end work deliverable | GDPval, Mercor Map | 91 / 7 |
| **Meta &** | **L6** | Testing the tests | Audit whether a score means what it claims | HELM, validity studies | 64 / 18 |
| **Research** | **L7** | Reproducing research | Replicate/rediscover a held result | PaperBench, ResearchClaw | 33 / 8 |
| | **L8** | Self-improvement | Measurably improve an AI system | RE-Bench, MLE-bench | 94 / 13 |
| **Unknown** | **L9** | Open problems | Verified new result unknown at cutoff | FrontierMath Open | 0 / 0 |
| **Answer** | **L10** | Hidden facts | Future fact revealed after cutoff | ForecastBench | 1 / 0 |
| | **L11** | Chaotic systems | Live forecast of sensitive dynamics | Live weather (not replay) | 0 / 0 |
| | **L12** | Laplace's demon | Predict any world state (ceiling) | None | 0 / 0 |

## Four Findings & Boundary Rules

1. **74.0% of new benchmarks (and 59.8% in model cards) are still L0–L2 exams.** Only **25%** (2,555 of 10,271) of new benchmarks even disclose enough to be levelled—check four fields before trusting a title: *what is scored, what the agent sees, what the evaluator knew before the run, and who checks the answer*.
2. **Toy vs. real gaps are massive:** The same coding models score **84–89%** on standalone problems (L1–L2) but **25–34%** on real repositories (L3) (Rahman et al., 2025). At **L5**, Mercor estimates **~90% of US working hours** have little or no benchmark coverage.
3. **Hard is not unknown (L8 → L9–L11):** Only **1 of 4,631** levelled records asks a question whose answer nobody held at run-start (macroeconomic nowcasts). Scoring on 2020 weather data is historical replay, not L11 live forecasting.
4. **Never average mixed suites:** Classify top-down (L12 → L0) and report L0 retrieval and L3 repo-editing tracks separately—never as one blended number.
