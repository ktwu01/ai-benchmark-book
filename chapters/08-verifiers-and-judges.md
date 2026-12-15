# Chapter 8: Verifiers, Rubrics, and LLM-as-a-Judge

As benchmarks climb from L1 quizzes to L5 whole jobs and L7 research, exact string matching breaks down. Yet both executable test suites and LLM judges introduce massive invisible error: independent audits found test defects in **59.4%** of frequently failed hard SWE-bench Verified items, **~30%** broken tasks in SWE-bench Pro, and **46%** (22/48) substantive errors in a random Humanity's Last Exam sample.

## The 2×2 Verification Grid (CS329Z)

Choose the strongest feasible verifier across two axes—**scoring granularity** and **reference type**:

| | **Static Reference** (Fixed ground truth) | **Relative Reference** (Head-to-head / Elo) |
|---|---|---|
| **Binary (0 / 1)** | Unit tests, formal proofs (SWE-bench, Terminal-Bench, OSWorld) | Win/loss bot battles (CodeClash, pairwise Arena) |
| **Continuous** | Speedup / profit / rubric score (SWE-fficiency, Vending-Bench) | Relative continuous ranking (AIRS-bench) |

Relative scoring resists saturation because a model is only as good as its strongest opponent; binary formal/unit tests offer zero ambiguity—*if* the test suite is clean. Audit every item against **five common defect modes**: (1) wrong/stale reference answer, (2) unstated hidden rubric criteria, (3) under-specified grader missing key requirements, (4) leaked test fixtures in the workspace, and (5) broken environment dependencies.

## The Math of Judge Bias (Rogan-Gladen Correction)

When using an LLM judge with sensitivity $q_1 = P(\text{Judge}=1 \mid \text{True}=1)$ and specificity $q_0 = P(\text{Judge}=0 \mid \text{True}=0)$ measured on human gold items ($m_1, m_0$), raw pass rate $\hat{p}_{\text{obs}} = p\,q_1 + (1-p)(1-q_0)$ is biased. **Rogan-Gladen (1978)** recovers the unbiased pass rate (`calc.py judge`):

$$\hat{p}_{\text{true}} = \frac{\hat{p}_{\text{obs}} + q_0 - 1}{q_1 + q_0 - 1}$$

With a mildly lenient judge ($q_1 = 0.95, q_0 = 0.70$, $n=500$, $m_1=m_0=100$):

| Observed $\hat{p}_{\text{obs}}$ | $q_1$ (TPR) | $q_0$ (TNR) | Corrected $\hat{p}_{\text{true}}$ | Raw Bias | Calibrated 95% CI |
|---:|---:|---:|---:|---:|---:|
| 45.0% | 0.95 | 0.70 | **23.1%** | **+21.9 pp** | [10.4%, 35.7%] |
| 72.0% | 0.92 | 0.80 | **72.2%** | −0.2 pp | [64.0%, 80.4%] |
| 85.0% | 0.95 | 0.70 | **84.6%** | +0.4 pp | [77.0%, 92.3%] |

> **The Compression Trap:** A lenient judge inflates a weak 23% model by **+21.9 pp** while barely moving an 85% model (+0.4 pp)—erasing real capability gaps. Always swap pairwise positions, control for verbosity (+5–15 pp bias), and cross-check across two independent judge families plus a human gold slice ($m \ge 100$).
