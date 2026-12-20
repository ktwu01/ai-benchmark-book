<!-- book-nav-start -->
[← Prev](07-contamination-and-leakage.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/08-verifiers-and-judges.md) · [Next →](09-agentic-harnesses.md)
<!-- book-nav-end -->

# Chapter 8: Verifiers, Specification Authorship, and Judge Calibration

Once benchmarks advance beyond L1 short-answer quizzes to L3 repository patches, L5
professional deliverables, and L7 scientific rediscovery, exact string matching
collapses. Yet replacing string match with executable test suites, formal proof
assistants, or `LLM-as-a-Judge` rubrics does not automatically establish ground
truth—**who wrote the specification, whether proxy checks actually execute, and whether
judges transfer out-of-sample** routinely dominate measured model gaps.

## The 2×2 Verification Grid and 2026 Grader-Defect Audits

John Yang
([Stanford CS329Z Notes](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/))
organizes agent verification along **granularity × reference anchor**:

| Granularity / Anchor | **Static Reference** (Fixed ground truth / state) | **Relative Reference** (Head-to-head opponent) |
|---|---|---|
| **Binary (`0 / 1`)** | Unit tests, DB end-state, Lean 4 (`SWE-bench`, `Terminal-Bench`, `τ-bench`) | Multi-round bot combat → Elo (`CodeClash`, pairwise arenas) |
| **Continuous** | Speedup ratio (`SWE-fficiency`: `20×` model / `50×` human = `0.4`), P&L (`Vending-Bench`) | Relative continuous frontier score (`AIRS-bench`) |

Executable tests feel objective, yet 2026 primary-source audits uncovered pervasive
verifier defects across flagship suites: OpenAI dropped `SWE-bench Verified` in February
2026 after finding **≥59.4%** of frequently failed hard items rejected valid patches;
`SWE-bench Pro` lost recommendation in July 2026 with **~30%** broken tasks; Epoch AI
found **46%** (`22/48`) substantive errors in sampled `HLE` items; and
`Terminal-Bench 2.1` audits found passing tasks that still passed after deleting
workspace files
([Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)). In scientific
computing, **ESM-Bench** (Wu, Cao, Mai, & Liu, 2026,
[arXiv:2611.28477](https://arxiv.org/abs/2611.28477)) audited **60** developer-commit
tasks across **6** Earth System Model repositories (`Noah-MP`, `CLM5`, `SUMMA`,
`ParFlow`, `MOM6`, `VIC`): while all 60 reference diffs applied cleanly, auditing **5**
archived patch fixtures against local proxy checkers showed **0 of 5** fixture diffs
even applied to supplied starting files—yet **3 of 5** text-pattern regex checkers
returned a `PASS`, alongside a `ParFlow` slope mismatch and a `VIC` assignment silently
overwriting vegetation-specific albedo. Every item review must screen five defect
classes: *(1) wrong/stale reference key, (2) unstated hidden rubric clauses, (3)
under-checking proxy graders (false positives), (4) leaked workspace test fixtures, and
(5) broken container dependencies.*

## The Specification Authorship Trap (`VeriBench`)

Even a sound formal verifier like **Lean 4** cannot save an evaluation when the agent
writes its own specification. On **VeriBench** (Miranda et al., 2026;
[All Benchmarks Are Wrong](https://benchmark-radar.org/blog/all-benchmarks-are-wrong-some-are-useful/)),
four frontier coding agents translated **255** shared Python tasks into Lean 4
implementations and formal correctness theorems:

| Frontier Agent | Own Theorems Proved ($p_{\text{self}}$) | Human Reference Coverage ($p_{\text{ref}}$) | Uncovered Spec Gap | Concrete Failure Mechanism |
|---|---:|---:|---:|---|
| `Claude Fable 5.1` | **100.0%** | **80.4%** (205/255) | 19.6% | Proves weakened self-authored postconditions |
| `GPT-5.6 Sol` | **96.0%** | **77.3%** (197/255) | 22.7% | Proved `nonempty → product`, omitting `product([]) == 1` |
| `GPT-6 Astra` | **100.0%** | **74.5%** (190/255) | 25.5% | Drops 1 in 4 edge-case/security clauses (`calc.py spec-gap`) |
| `Claude Opus 5` | **96.4%** | **72.2%** (184/255) | 27.8% | Under-specifies invariants while kernel returns `QED` |

The same pathology defeats LLM grading
([15 Agent Eval Techniques](https://benchmark-radar.org/blog/akshay-agent-eval-techniques/)):
**never let a working agent grade its own output or author the rubric**, because even a
separate clean-context judge model rubber-stamps omitted clauses if the worker wrote the
criteria (whereas single-agent self-introspection works well as an *inference-time
code-review step* inside Warp's workflow, never as the benchmark referee). Always run
deterministic end-state checks (ledger/DB state) *before* invoking an LLM judge, and pair
outcome checks with trajectory checks so agents cannot reach valid states via
unauthorized table reads.

## Rogan-Gladen Judge Calibration and Out-of-Sample Collapse (`CertJudge`)

An LLM judge with sensitivity $q_1 = P(\text{Judge}=1 \mid \text{True}=1)$ and
specificity $q_0 = P(\text{Judge}=0 \mid \text{True}=0)$ estimated on human gold labels
($m_1, m_0$) yields biased raw scores $\hat{p}_{\text{obs}} = p\,q_1 + (1-p)(1-q_0)$.
**Rogan-Gladen (1978)** recovers the unbiased pass rate and delta-method 95% CI
(`python3 calculations/calc.py judge --p-obs 0.45 --q1 0.95 --q0 0.70`):

$$\hat{p}_{\text{true}} = \frac{\hat{p}_{\text{obs}} + q_0 - 1}{q_1 + q_0 - 1}$$

| Observed $\hat{p}_{\text{obs}}$ | $q_1$ (TPR) | $q_0$ (TNR) | Calibrated $\hat{p}_{\text{true}}$ | Raw Judge Bias | Calibrated 95% CI ($n=500, m_1=m_0=100$) |
|---:|---:|---:|---:|---:|---:|
| 45.0% | 0.95 | 0.70 | **23.1%** | **+21.9 pp** | [10.4%, 35.7%] |
| 72.0% | 0.92 | 0.80 | **72.2%** | −0.2 pp | [64.0%, 80.4%] |
| 85.0% | 0.95 | 0.70 | **84.6%** | +0.4 pp | [77.0%, 92.3%] |

A lenient judge ($q_0 = 0.70$) inflates a weak 23.1% model by **+21.9 pp** while leaving
an 84.6% model nearly unchanged, compressing leaderboard spread. Worse, composite
judge-trust heuristics overfit small validation panels: in **CertJudge** (Miranda\*,
Hersch\* et al., ICML 2026 AI4Math), a 4-check variance-aware trust index
($\text{TI}_{\text{var}}$) achieved Spearman $\rho = \mathbf{0.833}$–$\mathbf{0.905}$ on
a 75-item dev panel, yet **collapsed to $\rho = \mathbf{-0.332}$** ($p = 0.91$) on a
pre-registered held-out panel of **18** new judge configurations—whereas a single
falsifiable property test (*deleting required theorems must lower the score*)
transferred cleanly at **$\rho = \mathbf{+0.558}$** ($p = 0.013$). Validate every judge
on held-out perturbations and human gold slices ($m \ge 100$) before trusting its
rankings.
