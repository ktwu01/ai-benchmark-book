# Chapter 4: Sample Size, Noise, and Statistical Power

A 2-percentage-point gain on a 200-item benchmark looks decisive on a launch slide. Mathematically, it is indistinguishable from a coin flip. Every benchmark score is a finite-sample estimate with a quantifiable noise floor.

## Binomial Standard Error and Confidence Intervals

For $n$ independent binary items with observed pass rate $\hat{p}$, the standard error is:

$$\text{SE}(\hat{p}) = \sqrt{\frac{\hat{p}(1-\hat{p})}{n}}$$

At $\hat{p} = 0.70$, a 95% Wilson confidence interval scales inversely with $\sqrt{n}$ (`calc.py se`):

| Items ($n$) | SE (pp) | 95% Wilson CI | Half-Width | Takeaway |
|---:|---:|---:|---:|---|
| 100 | 4.58 | [60.4%, 78.1%] | ±8.84 pp | Only detects massive (>15 pp) jumps |
| 300 | 2.65 | [64.6%, 74.9%] | ±5.16 pp | Standard small eval; ±5 pp noise band |
| 1,000 | 1.45 | [67.1%, 72.8%] | ±2.84 pp | Resolves ~3–4 pp differences reliably |
| 3,000 | 0.84 | [68.3%, 71.6%] | ±1.64 pp | Needed for tight frontier leaderboards |

## Paired vs. Unpaired Comparisons (The 2.7× Free Lunch)

When comparing Model A ($\hat{p}_1$) and Model B ($\hat{p}_2$) on the **exact same items**, their errors correlate strongly. Using **paired testing (McNemar's test)** depends only on the discordant fraction $d = P(A\text{ pass}, B\text{ fail}) + P(A\text{ fail}, B\text{ pass})$. For 80% power at $\alpha = 0.05$ with $d = 0.15$ (`calc.py power`):

| Comparison | Gap ($\Delta$) | Unpaired $n$ | Paired $n$ ($d=0.15$) | Paired Speedup |
|---|---:|---:|---:|---:|
| 70% vs. 75% | 5 pp | 1,251 | 469 | **2.7×** |
| 70% vs. 73% | 3 pp | 3,554 | 1,306 | **2.7×** |
| 70% vs. 71% | 1 pp | 32,647 | 11,771 | **2.8×** |

## Clustered Items & Rare-Failure Bounds

Two real-world traps inflate required sample sizes well beyond naive formulas:

- **Clustered items:** When $m$ questions share one passage or repo with intra-cluster correlation $\rho$, effective sample size shrinks to $n_{\text{eff}} = \frac{n}{1 + (m - 1)\rho}$. Ten items per repo at $\rho = 0.30$ turn 500 items into $n_{\text{eff}} \approx 135$. Always cluster-bootstrap CIs at the repo/document level.
- **Rare safety/deployment failures (Rule of Three):** A budget sized for average accuracy cannot certify a low severe-failure rate. With **0 observed failures** in $n$ independent trials, the exact one-sided 95% upper confidence bound is $p_{\text{upper}} = 1 - 0.05^{1/n} \approx 3/n$ (`calc.py rare-failure`): `0/100` still allows a **2.95%** failure rate, and even `0/1,000` only bounds severe failures at **≤ 0.30%**.
