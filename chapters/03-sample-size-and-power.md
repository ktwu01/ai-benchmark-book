# Chapter 3: Sample Size, Noise, and Statistical Power

A 2-percentage-point gain on a 200-item benchmark looks decisive on a launch slide. Mathematically, it is indistinguishable from a coin flip. Every benchmark score is a finite-sample estimate with a quantifiable noise floor.

## Binomial Standard Error and Confidence Intervals

For $n$ independent binary (pass/fail) items with observed pass rate $\hat{p}$, the standard error is:

$$\text{SE}(\hat{p}) = \sqrt{\frac{\hat{p}(1-\hat{p})}{n}}$$

At $\hat{p} = 0.70$, a 95% Wilson confidence interval scales inversely with $\sqrt{n}$ (reproduce with `calc.py se`):

| Items ($n$) | SE (pp) | 95% Wilson CI | Half-Width | Takeaway |
|---:|---:|---:|---:|---|
| 100 | 4.58 | [60.4%, 78.1%] | ±8.84 pp | Only detects massive (>15 pp) jumps |
| 300 | 2.65 | [64.6%, 74.9%] | ±5.16 pp | Standard small eval; ±5 pp noise band |
| 1,000 | 1.45 | [67.1%, 72.8%] | ±2.84 pp | Resolves ~3–4 pp differences reliably |
| 3,000 | 0.84 | [68.3%, 71.6%] | ±1.64 pp | Needed for tight frontier leaderboards |

## Paired vs. Unpaired Comparisons (The 2.7× Free Lunch)

When comparing Model A ($\hat{p}_1$) and Model B ($\hat{p}_2$) on the **exact same items**, their errors are strongly correlated: easy items pass for both, hard items fail for both. Treating them as two independent samples wastes most of your statistical power.

Instead, use **paired testing (McNemar's test)**, which depends only on the **discordant fraction** $d = P(A\text{ pass}, B\text{ fail}) + P(A\text{ fail}, B\text{ pass})$. For 80% power at $\alpha = 0.05$ with typical discordance $d = 0.15$ (`calc.py power`):

| Comparison | Gap ($\Delta$) | Unpaired $n$ | Paired $n$ ($d=0.15$) | Paired Speedup |
|---|---:|---:|---:|---:|
| 70% vs. 75% | 5 pp | 1,251 | 469 | **2.7×** |
| 70% vs. 73% | 3 pp | 3,554 | 1,306 | **2.7×** |
| 70% vs. 71% | 1 pp | 32,647 | 11,771 | **2.8×** |

## Clustered Items Shrink Effective Sample Size

Many benchmarks group multiple questions under one passage, codebase, or repository. If items inside a cluster of size $m$ share intra-cluster correlation $\rho$, the **effective sample size** shrinks by the design effect:

$$n_{\text{eff}} = \frac{n}{1 + (m - 1)\rho}$$

Ten questions per repo with $\rho = 0.30$ turn 500 items into $n_{\text{eff}} = 500 / 3.7 \approx 135$. Always compute cluster-bootstrapped CIs at the repo or document level—not the item level.
