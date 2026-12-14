# Chapter 5: Saturation, Headroom, and Benchmark Half-Life

Benchmarks are perishable goods. MMLU, GSM8K, and HumanEval each went from "grand challenge" to >90% saturated in roughly two years. Once top models cluster near the ceiling, remaining errors are often **label noise and ambiguous prompts** rather than model flaws—meaning the benchmark stops measuring intelligence and starts measuring who overfit the quirks.

## Defining Headroom and Half-Life

Let $C$ be a benchmark's **effective ceiling** (the published human expert baseline, or 100% when items are formally verified without label error). At time $t$, the remaining **headroom** is:

$$H(t) = C - s(t)$$

Following the survival-analysis framework in [Benchmark Half-Life](https://github.com/ktwu01/benchmark-radar), a benchmark's **half-life ($t_{1/2}$)** is the time required for the best reported score to close **half** of the initial gap $H(t_0)$ to the ceiling. Under exponential headroom decay $H(t) = H(t_0)e^{-\lambda t}$, $t_{1/2} = \frac{\ln 2}{\lambda}$ (reproduce via `calc.py halflife`):

| Regime | Score Trajectory ($C=100\%$) | Elapsed | Gap Closed | Half-Life ($t_{1/2}$) |
|---|---|---:|---:|---:|
| Fast saturation (L1 quiz) | 40% → 85% | 12 mo | 75.0% | **6.0 months** |
| Moderate applied (L3 coding) | 20% → 60% | 12 mo | 50.0% | **12.0 months** |
| Frontier open-ended (L5–L8) | 10% → 28% | 12 mo | 20.0% | **37.3 months** |

## Why Survival Analysis Beats Curve Fitting

Most benchmarks in the wild have **not** yet closed half their headroom. Dropping those benchmarks creates massive survivorship bias—making benchmarks look like they saturate faster than they actually do.

The right statistical tool is **survival analysis (Kaplan-Meier curves + Cox proportional hazards)**:
- **Event:** Best score first crosses $s(t_0) + 0.5\,(C - s(t_0))$.
- **Right-censoring:** Benchmarks that have not yet hit the event remain in the risk set up to their last dated observation. The censored fraction is itself a primary result.

## The Protocol-Drift Illusion of Saturation

Before declaring a benchmark "saturated," verify that the near-ceiling scores actually share a fixed test version and evaluation protocol. In the **Benchmark Radar v0.16.0 saturation audit** across 8 headline benchmarks (AIME, Arena-Hard, DeepSearchQA, HMMT, MATH-500, MathVision, SWE-bench Verified, $\tau^2$-bench), **not a single raw best score repeated under its own exact setup**—and for AIME, Arena-Hard, and SWE-bench Verified, the highest *repeated* protocol remained more than 5 points below the ceiling. Apparent saturation is often just unaligned protocols masquerading as progress.
