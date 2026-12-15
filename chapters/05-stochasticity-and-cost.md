# Chapter 5: Stochasticity, `pass@k`, and Cost-Normalized Evaluation

Modern LLMs are stochastic samplers, and reasoning models trade extra inference-time tokens for accuracy. Evaluating a model with a single greedy rollout at temperature 0 hides both its **peak capability** and its **production reliability**.

## Capability (`pass@k`) vs. Reliability (`pass^k`)

Suppose you draw $n$ independent rollouts per problem and $c$ of them pass ($p = c/n$). Two metrics answer opposite operational questions:

- **`pass@k` (Capability):** Probability that *at least one* of $k$ attempts succeeds (Chen et al., 2021):
  $$\text{pass@}k = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}$$
  Measures **ceiling potential** when a cheap verifier (unit tests, compiler, formal checker) can select the winning rollout.
- **`pass^k` (Reliability):** Probability that *all* $k$ consecutive attempts succeed:
  $$\text{pass}^k = p^k$$
  Measures **deployment trustworthiness** when no automatic verifier exists (e.g., an irreversible customer or ops action).

For a model with 50% single-try accuracy ($n=16, c=8$; reproduce via `calc.py passk`):

| Rollouts ($k$) | `pass@k` (At least 1 succeeds) | `pass^k` (All $k$ succeed) | Operational Meaning |
|---:|---:|---:|---|
| 1 | 50.0% | 50.00% | Single-shot baseline |
| 2 | 76.7% | 25.00% | Best-of-2 jumps +26.7 pp; 2-step chain drops in half |
| 4 | 96.2% | 6.25% | Nearly solved with a verifier; unusable without one |
| 8 | 100.0% | 0.39% | Verifier makes 50% feel like 100%; autonomous chain fails 99.6% |

> **Engineering Rule:** Never compare `pass@1` of a single-call model against `best-of-16` or majority-vote (`cons@64`) of a reasoning model without placing both on the same compute axis.

## Pareto Frontiers: Accuracy Is Meaningless Without Cost

On frontier long-horizon benchmarks, token cost varies by orders of magnitude: on Mercor's **OWE-Bench** (4–18 hour tasks), top models averaged **211 million tokens** and **$105–$234 per task**. A model scoring 82% at $200/task is not strictly better than one scoring 79% at $2/task. Every serious report should plot a **2D Pareto frontier**:

1. **X-axis (log scale):** Total inference cost in USD (or total output + tool tokens) per task.
2. **Y-axis:** Task accuracy (with 95% confidence bands).
3. **Latency SLA:** Report $p50$ and $p95$ wall-clock latency alongside accuracy; timeouts must count as **failures**, never excluded items.
