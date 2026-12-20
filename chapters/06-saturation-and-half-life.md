<!-- book-nav-start -->
[← Prev](05-stochasticity-and-cost.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/06-saturation-and-half-life.md) · [Next →](07-contamination-and-leakage.md)
<!-- book-nav-end -->

# Chapter 6: Saturation, Headroom, and Benchmark Half-Life

Static AI benchmarks are perishable instruments. In **Benchmarks' Last Exam**
(`arXiv:2611.27622`, Zhu & Cat, 2026; `benchmarks-last-exam.com`), longitudinal tracking of **86 mainstream
100-point benchmarks** from September 2020 through November 2026—reported in Aaron
Shen's investigative analysis
([Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/))—documented a
**75% collapse in median benchmark half-life, from 15.0 months in the early 2020s to
just 3.8 months in 2026**. Median effective lifespan fell from **9.7 months (2025) to
8.2 months (2026)**: compare historical workhorses `MATH` (**38.3 mo**), `MMLU` (**25.4
mo**), `SWE-bench Verified` (**18 mo**), and `GPQA Diamond` (**12.5 mo**) against
`AIME 2025` (**2.1 months**). Because authoring and validating a rigorous benchmark
requires **6 to 12 months**, static test suites now decay faster than human experts can
build them. Independently, Akhtar, Reuel et al. (ICML 2026, *When AI Benchmarks
Plateau*, `arXiv:2602.16763`) classified **29 of 60 (48.3%)** widely used LLM benchmarks
as highly or very highly saturated.

## Defect-Adjusted Ceilings and Exponential Half-Life

A benchmark rarely saturates at 100.0%. When fraction $d$ of items contain mislabeled
keys, ambiguous specs, or broken unit tests, the **effective ceiling** drops to
$C_{\text{eff}} = 1 - d$
(`python3 calculations/calc.py defect-ceiling --defect-rate 0.15 --observed 0.75`).
Because large human test sets routinely carry ~15% wording ambiguity and label noise,
*Benchmarks' Last Exam* sets the practical **saturation line at 75%**: above 75%, true
capability differences compress into a $<3\text{ pp}$ defect-and-sampling noise band.

| Audited Item Defect Rate ($d$) | Observed Model Score | Effective Ceiling ($C_{\text{eff}}$) | True Remaining Headroom | Reference Defect Audit |
|---:|---:|---:|---:|---|
| 15% | 75% | **85%** | **10 pp** | Typical large human-authored exam noise floor |
| 30% | 65% | **70%** | **5 pp** | `SWE-bench Pro` (~30% broken tasks, July 2026) |
| 46% | 50% | **54%** | **4 pp** | Epoch AI 48-item `HLE` audit (22/48 = 46% flawed) |

Remaining headroom at time $t$ is $H(t) = C - s(t)$. Under exponential headroom decay
$H(t) = H(t_0)e^{-\lambda t}$, **benchmark half-life**$t_{1/2} = \frac{\ln 2}{\lambda}$
measures the months elapsed to close the first 50% of initial headroom
(`python3 calculations/calc.py halflife --s0 40 --s1 85 --ceiling 100 --months 12`):

| Evaluation Regime | 12-Month Trajectory ($C=100\%$) | Headroom Closed | Half-Life ($t_{1/2}$) |
|---|---|---:|---:|
| Fast saturation (L1–L2 static exam) | 40% → 85% | 75.0% | **6.0 months** |
| Moderate applied repo benchmark (L3) | 20% → 60% | 50.0% | **12.0 months** |
| Open-ended / environment workflow (L5–L8) | 10% → 28% | 20.0% | **37.3 months** |

## The Protocol-Drift Illusion: Benchmark Radar `v0.16.0` Saturation Audit

Many viral "benchmark solved!" announcements are statistical mirages created by plotting
incompatible evaluation protocols on one axis. In the **Benchmark Radar `v0.16.0`
protocol-aware saturation audit** (`ktwu01/benchmark-half-life-paper`), researchers
tested **8** headline benchmarks whose raw best published score sat within $\le 5$
points of 100%, checking whether that score belonged to a
`(test_version, evaluation_protocol)` stratum repeated across $\ge 2$ dates:

| Benchmark | Raw Best Score | Raw Headroom | Repeated-Protocol Headroom ($\ge 2$ dates) | Audit Verdict & Confound |
|---|---:|---:|---:|---|
| **`AIME`** | 99.2 | 0.8 pts | **20.2 pts** (79.8 best) | **Replace** — 99.2 used isolated 163,840-token + `GPT-5.5` judge setup |
| **`Arena-Hard`** | 95.6 | 4.4 pts | **7.7 pts** (92.3 best) | **Replace** — 95.6 thinking-mode setup appeared on one date only |
| **`SWE-bench Verified`** | 96.0 | 4.0 pts | **19.4 pts** (80.6 best) | **Replace** — 96.0 used isolated 5-trial adaptive-thinking max-effort protocol |
| **`HMMT`** | 97.3 | 2.7 pts | **4.8 pts** (single org) | **Qualify** — raw best isolated; repeated `think max, pass@1` comes from 1 org |
| **`DeepSearchQA`** | 95.0 | 5.0 pts | *None* (1 date) | **Qualify** —`F1, reasoning=max` never repeated across dates |
| **`MATH-500`** | 98.0 | 2.0 pts | *None* (1 date) | **Qualify** — no exact protocol stratum spans two dates |
| **`MathVision`** | 97.8 | 2.2 pts | *None* (1 date) | **Qualify** —`reasoning=max, with Python` isolated to one date |
| **`tau2-bench`** | 99.3 | 0.7 pts | *None* (1 date) | **Qualify** —`Thinking (High), Telecom` isolated to one date |

**Zero of eight** raw near-ceiling records repeated under their own setup, and on three
of the four benchmarks with any repeated series (`AIME`, `Arena-Hard`,
`SWE-bench Verified`), protocol-controlled headroom remained **7.7 to 20.2 points**
below ceiling.

## Survival Analysis & Durable Upgrade Paths

1. **Model Half-Life via Survival Analysis, Never Naive Curve Fitting:** Restricting half-life averages to already-saturated benchmarks introduces severe survivorship bias. Treat half-headroom closure as a time-to-event outcome using **Kaplan–Meier** estimators by BFE level band and **Cox proportional hazards** regressions controlling for attempt volume, domain, and release year—keeping unsaturated benchmarks **right-censored** at their last dated reading.
2. **Replace Static Hardening with Structural Durability:** Making static prompts trickier buys only 2–4 months. Long useful windows come from stateful environments (L3–L5), continuous speedup/profit metrics (`SWE-fficiency`), relative opponent Elo (`CodeClash`), rolling live cutoffs (L9–L12), and continuous software maintenance that retires defective items via versioned point releases.
