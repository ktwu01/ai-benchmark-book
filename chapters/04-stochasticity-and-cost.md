# Chapter 4: Stochasticity, `pass@k`, and Cost-Normalized Evaluation

Modern LLMs are stochastic samplers, and reasoning models trade extra inference-time tokens for accuracy. Evaluating a model with a single greedy rollout at temperature 0 hides both its **peak capability** and its **production reliability**.

## Capability (`pass@k`) vs. Reliability (`pass^k`)

Suppose you draw $n$ independent rollouts per problem and $c$ of them pass ($p = c/n$). Two metrics answer opposite operational questions:

- **`pass@k` (Capability):** Probability that *at least one* of $k$ attempts succeeds. The unbiased estimator (Chen et al., 2021) is:
  $$\text{pass@}k = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}$$
  This measures **ceiling potential** when you have a cheap verifier (e.g., unit tests or a compiler) to pick the winning rollout.
- **`pass^k` (Reliability):** Probability that *all* $k$ consecutive attempts succeed:
  $$\text{pass}^k = p^k$$
  This measures **deployment trustworthiness** when no automatic verifier exists (e.g., a customer-facing agent executing an irreversible action).

For a model with 50% single-try accuracy ($n=16, c=8$; reproduce via `calc.py passk`):

| Rollouts ($k$) | `pass@k` (At least 1 succeeds) | `pass^k` (All $k$ succeed) | Operational Meaning |
|---:|---:|---:|---|
| 1 | 50.0% | 50.00% | Single-shot baseline |
| 2 | 76.7% | 25.00% | Best-of-2 jumps +26.7 pp; 2-step chain drops in half |
| 4 | 96.2% | 6.25% | Nearly solved with a verifier; unusable without one |
| 8 | 100.0% | 0.39% | Verifier makes 50% feel like 100%; autonomous chain fails 99.6% |

> **Engineering Rule:** Never compare `pass@1` of a single-call model against `best-of-16` or majority-vote (`cons@64`) of a reasoning model without putting both on the same compute axis.

## Pareto Frontiers: Accuracy Is Meaningless Without Cost

A model that scores 82% by spending $1.20 and 80,000 thinking tokens per problem is not strictly "better" than a model that scores 79% for $0.02 and 1,500 tokens. Every serious benchmark report should plot a **2D Pareto frontier**:

1. **X-axis (log scale):** Total inference cost in USD (or total output + tool tokens) per task.
2. **Y-axis:** Task accuracy (with 95% confidence bands).
3. **Latency SLA:** Report $p50$ and $p95$ wall-clock latency alongside accuracy; a model that times out on 12% of tasks must count timeouts as **failures**, never excluded items.
