<!-- book-nav-start -->
[← Prev](03-levels-of-benchmarks.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/04-sample-size-and-power.md) · [Next →](05-stochasticity-and-cost.md)
<!-- book-nav-end -->

# Chapter 4: Sample Size, Psychometrics, and Statistical Power

A 2-percentage-point lead on a 200-item benchmark looks decisive on a release graphic.
Under basic sampling theory, it is indistinguishable from a coin toss. Every finite
benchmark score is a random variable whose standard error, correlation structure, and
tail bounds dictate which claims are scientifically defensible.

## Binomial Standard Error and Wilson Confidence Intervals

For $n$ independent binary items with observed accuracy $\hat{p}$, the sampling standard
error is:

$$\text{SE}(\hat{p}) = \sqrt{\frac{\hat{p}(1-\hat{p})}{n}}$$

Because symmetric Wald intervals ($\hat{p} \pm 1.96\,\text{SE}$) overshoot $[0, 1]$ near
high accuracy ceilings, always report **95% Wilson score intervals**. At
$\hat{p} = 0.70$, uncertainty shrinks only with $\sqrt{n}$
(`python3 calculations/calc.py se --p 0.70 --n 300`):

| Items ($n$) | SE (pp) | 95% Wilson CI | Half-Width | Resolving Power |
|---:|---:|---:|---:|---|
| 100 | 4.58 | [60.4%, 78.1%] | ±8.84 pp | Detects only coarse (>15 pp) architectural leaps |
| 300 | 2.65 | [64.6%, 74.9%] | ±5.16 pp | Typical coding split (`SWE-bench Lite`); ±5 pp noise floor |
| 1,000 | 1.45 | [67.1%, 72.8%] | ±2.84 pp | Resolves ~3–4 pp model differences reliably |
| 3,000 | 0.84 | [68.3%, 71.6%] | ±1.64 pp | Minimum scale for dense sub-2 pp frontier rankings |

Jason Wei reaches the same threshold from practice
([*Successful language model evals*](https://www.jasonwei.net/blog/evals), 2024). An
eval with too few examples swings from checkpoint to checkpoint during training, and
researchers stop using it. He suggests at least 1,000 examples, and more for
multiple-choice evals.

## Paired McNemar Testing: The 2.7× Sample-Size Free Lunch

Comparing two models using independent summary percentages discards item-level
covariance. Because hard items stump both models and easy items pass both, evaluating
Model A ($\hat{p}_1$) and Model B ($\hat{p}_2$) on the **exact same items** enables
**paired McNemar testing**, where variance depends solely on the discordant fraction
$d = P(A\text{ pass}, B\text{ fail}) + P(A\text{ fail}, B\text{ pass})$. For 80%
statistical power at two-sided $\alpha = 0.05$ and typical frontier discordance
$d = 0.15$
(`python3 calculations/calc.py power --p1 0.70 --p2 0.73 --discordance 0.15`):

| Target Comparison | Effect ($\Delta$) | Unpaired $n$ (per model) | Paired $n$ ($d=0.15$) | Sample Reduction |
|---|---:|---:|---:|---:|
| 70% vs. 75% | 5 pp | 1,251 | 469 | **2.7×** |
| 70% vs. 73% | 3 pp | 3,554 | 1,306 | **2.7×** |
| 70% vs. 71% | 1 pp | 32,647 | 11,771 | **2.8×** |

Publishing per-item `0/1` response matrices lets downstream researchers run paired tests
without re-spending thousands of GPU dollars.

## Error Bars on Every Reported Score (Miller, 2024)

Evan Miller's *Adding Error Bars to Evals* (Anthropic, 2024,
[arXiv:2411.00640](https://arxiv.org/abs/2411.00640)) treats each eval as an experiment.
The questions are a random draw from an unseen super-population of questions, and the
reported score estimates the mean over that population. From this framing he makes five
recommendations:

1. **Report a standard error with every score**, computed from the Central Limit Theorem.
2. **Cluster the standard error when questions come in groups** (several questions per passage, or one question translated into many languages). On Anthropic models, clustered standard errors were **3.05×** the naive value on `DROP`, **1.88×** on `MGSM`, and **1.10×** on `RACE-H`. Report the number of clusters next to the number of questions.
3. **Reduce within-question variance.** Without chain-of-thought, score the next-token probability of the correct answer, which removes sampling noise from the estimate. With chain-of-thought, sample each question $K$ times and average. In his uniform-difficulty example, $K = 2$ cuts estimator variance by 1/3, and no value of $K$ can cut it by more than 2/3. Do not lower the sampling temperature to make scores less noisy.
4. **Compare models on question-level paired differences:**
   $$\text{SE}_{A-B,\text{paired}} = \sqrt{\text{SE}_A^2 + \text{SE}_B^2 - 2\,\text{SE}_A\,\text{SE}_B\,\text{Corr}(s_A, s_B)}$$

   Question scores are positively correlated even across unrelated models, so pairing reduces variance at no extra cost. A technical report that compares models should list each pairwise difference, its paired standard error, and the score correlation.
5. **Run a power analysis before the eval** to check whether the eval, or a subsample of it, can detect the effect of interest. When subsampling a clustered eval, draw whole clusters.

The McNemar calculation above is the binary case of recommendation 4. The
$n_{\text{eff}}$ formula below gives the size of the correction in recommendation 2 when
every cluster has $m$ items with intra-cluster correlation $\rho$.

## Clustered Items and Clopper-Pearson Rare-Failure Bounds

Two structural traps invalidate textbook sample-size formulas in real deployments:

- **Intra-Cluster Correlation ($n_{\text{eff}}$):** When $m$ prompts share one source repository, legal contract, or patient chart with intra-cluster correlation $\rho$, effective sample size collapses to:
  $$n_{\text{eff}} = \frac{n}{1 + (m - 1)\rho}$$

  At $m = 10$ tasks per repository and $\rho = 0.30$, a 500-item benchmark yields $n_{\text{eff}} = 500 / 3.7 \approx 135$, nearly doubling true confidence-interval widths. Always cluster-bootstrap standard errors at the repository or document level.

- **Rare Catastrophic Harm Certification (Rule of Three):** Sample sizes adequate for estimating mean accuracy cannot certify low severe-failure rates (sandbox escapes, PII leaks, destructive SQL). Observing **0 severe failures** across $n$ independent representative trials yields an exact one-sided 95% Clopper-Pearson upper bound $p_{\text{upper}} = 1 - 0.05^{1/n} \approx 3/n$ (`python3 calculations/calc.py rare-failure --n 1000 --failures 0`):

| Independent Trials ($n$) | Observed Failures | Exact 95% Upper Bound | Rule of Three ($3/n$) | Safety Implication |
|---:|---:|---:|---:|---|
| 100 | 0 | **2.95%** | 3.00% | Up to ~1 in 34 runs may still fail catastrophically |
| 300 | 0 | **0.99%** | 1.00% | Bounds severe harm only below ~1% |
| 1,000 | 0 | **0.30%** | 0.30% | Standard AIMS rule-of-thumb for ≤0.3% tail bound |
| 3,000 | 0 | **0.10%** | 0.10% | Required to certify ≤1-in-1,000 operational risk |

## Psychometric Models and Adaptive Evaluation Budgets

Classical accuracy treats every item as interchangeable. Stanford AIMS's `torch_measure`
toolkit
([Why AI Benchmarks Are Broken](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/))
brings four psychometric upgrades—and two crucial caveats—to AI measurement:

1. **Item Response Theory (IRT / Rasch):** Jointly estimates latent system ability $\theta_i$ and item difficulty/discrimination $(\beta_j, \alpha_j)$, explaining why $+10\text{ pp}$ at 50% is a far smaller capability jump than $+10\text{ pp}$ at 90% (though Madaan et al., 2024, `arXiv:2406.10229`, caution that simple prompt/format stabilization sometimes reduces LLM variance more reliably than post-hoc IRT scaling).
2. **Bradley–Terry Pairwise Models:** Convert head-to-head preference win matrices into continuous interval ratings with uncertainty bands.
3. **Generalizability Theory (G-Theory):** Partitions observed score variance into $\sigma^2_{\text{system}} + \sigma^2_{\text{task}} + \sigma^2_{\text{judge}} + \sigma^2_{\text{residual}}$, revealing whether evaluation dollars should buy more items or a cleaner verifier.
4. **Adaptive & Predictive Evaluation (Brier-Scored Budgets):** NeurIPS 2026's **Predictive AI Evaluation Competition** tests active item selection under extreme budgets of **`0, 1, 3, 7, 15, 31`** observed labels per `(system, benchmark)` pair, scored by proper **Brier score** on held-out items. *Safety caveat:* Computerized Adaptive Testing (CAT) aggressively prunes low-discrimination items—never let adaptive pruning drop rare-harm safety probes that almost all models pass until one catastrophic regression fails them.
