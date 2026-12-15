# Chapter 6: Saturation, Headroom, and Benchmark Half-Life

Benchmarks are perishable goods. Across **86 mainstream 100-point benchmarks** (2020–2026), median **half-life shrank 75%—from 15.0 months to 3.8 months**—and median effective lifespan fell to **8.2 months** (vs. MMLU 25.4 mo, MATH 38.3 mo, AIME 2025 2.1 mo). Because building a serious benchmark takes **6–12 months**, static tests now saturate almost as fast as teams can ship them. Similarly, ICML 2026's *When AI Benchmarks Plateau* classified **29 of 60** benchmarks as highly or very highly saturated.

## Defining Headroom, Defect Ceiling, and Half-Life

Let $C$ be a benchmark's **effective ceiling**—reduced below 100% by item ambiguity and label defects ($C_{\text{eff}} = 1 - d$; `calc.py defect-ceiling`). Because large human-authored sets often carry ~15% defect/ambiguity noise, once top scores pass **75%**, model gaps shrink into the error band. Remaining headroom is $H(t) = C - s(t)$, and **half-life ($t_{1/2}$)** is the time to close half of $H(t_0)$ under $H(t) = H(t_0)e^{-\lambda t}$ (`calc.py halflife`):

| Regime | Score Trajectory ($C=100\%$) | Elapsed | Gap Closed | Half-Life ($t_{1/2}$) |
|---|---|---:|---:|---:|
| Fast saturation (L1 quiz) | 40% → 85% | 12 mo | 75.0% | **6.0 months** |
| Moderate applied (L3 coding) | 20% → 60% | 12 mo | 50.0% | **12.0 months** |
| Frontier open-ended (L5–L8) | 10% → 28% | 12 mo | 20.0% | **37.3 months** |

## Survival Analysis & The Protocol-Drift Illusion

- **Use survival analysis (Kaplan-Meier + Cox PH):** Dropping benchmarks that have not yet saturated causes severe survivorship bias. Keep un-saturated benchmarks as **right-censored** observations up to their last dated score; the censored fraction is itself a primary result.
- **Verify protocol stability before calling saturation:** In the **Benchmark Radar v0.16.0 saturation audit** across 8 headline benchmarks (AIME, Arena-Hard, DeepSearchQA, HMMT, MATH-500, MathVision, SWE-bench Verified, $\tau^2$-bench), **not a single raw best score repeated under its own exact setup**—and for AIME, Arena-Hard, and SWE-bench Verified, the highest *repeated* protocol stayed >5 points below ceiling.

## Which Upgrade Paths Actually Extend Lifespan?

1. **Static hardening saturates fast:** Adding more distractors or stricter output formats buys only a brief pause.
2. **Environment & open-endedness endure:** Moving from static Q&A to interactive environments, continuous scoring, opponent-based Elo, or live cutoffs (L9–L11) extends the useful window far longer.
3. **Continuous maintenance:** Treating benchmarks as living software (e.g., Terminal-Bench retiring broken items and adding fresh ones) trades one-off R&D for ongoing engineering.
