# Chapter 7: Grading at Scale — Verifiers, Rubrics, and LLM-as-a-Judge

As benchmarks climb from L1 quizzes to L5 whole jobs and L7 research, exact string matching breaks down. There are a thousand valid ways to refactor a module or write a legal memo. Teams turn to **LLM-as-a-Judge**—and frequently introduce 10–25 percentage points of invisible systematic error.

## The Verifier Hierarchy (Always Pick the Strongest Feasible Tier)

1. **Formal / Mathematical Verifier** (Lean, Coq, SAT solver): Zero false positives; gold standard where applicable.
2. **Executable Test Harness** (unit tests, compilers, simulation assertions): High precision, but vulnerable to weak test coverage or reward hacking.
3. **Decomposed Checklist Rubric** (binary atomic criteria graded independently): Dramatically lower variance than holistic 1–10 scoring.
4. **LLM-as-a-Judge (Pairwise or Pointwise):** Scales to open-ended tasks, but requires explicit statistical calibration against human ground truth.

## The Math of Judge Bias (Rogan-Gladen Correction)

Suppose a binary LLM judge has **sensitivity** $q_1 = P(\text{Judge}=1 \mid \text{True}=1)$ and **specificity** $q_0 = P(\text{Judge}=0 \mid \text{True}=0)$, measured on a small human-labeled calibration set ($m_1$ positive, $m_0$ negative). Even if the judge looks "pretty accurate," its raw observed pass rate $\hat{p}_{\text{obs}} = p\,q_1 + (1-p)(1-q_0)$ is biased. The **Rogan-Gladen (1978) estimator** recovers the unbiased true pass rate:

$$\hat{p}_{\text{true}} = \frac{\hat{p}_{\text{obs}} + q_0 - 1}{q_1 + q_0 - 1}$$

Watch what happens with a mildly lenient judge ($q_1 = 0.95, q_0 = 0.70$, $n=500$, $m_1=m_0=100$; reproduce via `calc.py judge`):

| Observed $\hat{p}_{\text{obs}}$ | $q_1$ (TPR) | $q_0$ (TNR) | Corrected $\hat{p}_{\text{true}}$ | Raw Bias | Calibrated 95% CI |
|---:|---:|---:|---:|---:|---:|
| 45.0% | 0.95 | 0.70 | **23.1%** | **+21.9 pp** | [10.4%, 35.7%] |
| 72.0% | 0.92 | 0.80 | **72.2%** | −0.2 pp | [64.0%, 80.4%] |
| 85.0% | 0.95 | 0.70 | **84.6%** | +0.4 pp | [77.0%, 92.3%] |

> **The Compression Trap:** A lenient judge ($q_0 = 0.70$) inflates a weak 23% model to 45% (**+21.9 pp**), while barely moving an 85% model (+0.4 pp). **Uncalibrated LLM judges compress leaderboards and erase real capability gaps.**

## Three Mandatory Judge Safeguards

- **Swap positions** in every pairwise comparison to cancel position bias (report tie/inconsistency rate).
- **Control for length** (verbosity bias routinely adds +5–15 pp to longer, fluffier answers).
- **Avoid self-preference:** Never evaluate Model X exclusively with a judge from Model X's own family; cross-check against at least two independent judge families plus a human gold slice ($m \ge 100$).
