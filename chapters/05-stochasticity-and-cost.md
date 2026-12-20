<!-- book-nav-start -->
[← Prev](04-sample-size-and-power.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/05-stochasticity-and-cost.md) · [Next →](06-saturation-and-half-life.md)
<!-- book-nav-end -->

# Chapter 5: Stochasticity, pass@k vs. pass^k, and Cost-Latency Frontiers

Modern language models are stochastic samplers, and test-time reasoning agents convert
extra inference tokens, tool retries, and subagent handoffs directly into higher scores.
Evaluating a model with a single temperature-0 call conceals both its
**verifier-assisted capability ceiling** and its **unassisted operational fragility**.

## Capability (`pass@k`) vs. Operational Reliability (`pass^k`)

Draw $n$ independent rollouts on a task and observe $c$ passing executions (empirical
pass probability $p = c/n$). Two metrics—highlighted across production agent evaluation
practice
([15 Agent Eval Techniques](https://benchmark-radar.org/blog/akshay-agent-eval-techniques/))—answer
opposite deployment questions:

- **`pass@k` (Verifier-Assisted Capability):** The unbiased estimator of the probability that *at least one* of $k$ independent rollouts succeeds (Chen et al., 2021):
  $$\text{pass@}k = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}$$

  `pass@k` measures peak potential *only when an automated oracle or cheap verifier* (compiler, unit-test suite, Lean 4 kernel) exists at runtime to filter out the $k - 1$ failing attempts.

- **`pass^k` (Autonomous Reliability):** The probability that *every single one* of $k$ trials (or $k$ sequential workflow stages) succeeds without error:
  $$\text{pass}^k = p^k$$

  `pass^k` governs real-world customer operations, database migrations, and financial execution where no oracle catches mistakes before side effects commit.

For an agent with 50% single-run accuracy ($n=16, c=8$; reproduce via
`python3 calculations/calc.py passk --n 16 --c 8 --k 4`):

| Budget ($k$) | `pass@k` (≥1 of $k$ passes) | `pass^k` (All $k$ pass) | Operational Interpretation |
|---:|---:|---:|---|
| 1 | 50.0% | 50.00% | Single-rollout baseline |
| 2 | 76.7% | 25.00% | Best-of-2 jumps +26.7 pp; 2-run consistency halves |
| 4 | 96.2% | 6.25% | Near-ceiling with unit tests; fails 15 of 16 four-step runs |
| 8 | 100.0% | 0.39% | Looks "solved" on `pass@8`; 99.61% failure rate in unverified production |

> **Compute-Parity Rule:** Never rank `pass@1` of a single-pass model against `best-of-16`, majority vote (`cons@64`), or unbounded retry loops unless total compute is normalized on the horizontal axis.

## Protocol Confounding: Tokens, Dollars, and Wall-Clock Wait Time

As John Yang emphasizes in Stanford CS329Z
([What Makes an Agent Benchmark Good?](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/)),
*"whatever the evaluation protocol leaves unfixed is exactly what runners will vary."*
Three budget confounds routinely distort agent leaderboards:

1. **Step Caps vs. Dollar Caps:** Capping an evaluation at 100 agent turns treats a `$0.15/1M`-token small model identically to a frontier reasoning model spending 160K thinking tokens per turn. Conversely, a fixed `$5.00` dollar cap tests API pricing alongside intelligence. Publish both **token/turn curves** and **USD cost curves**.
2. **Extreme Long-Horizon Spend:** On Mercor's **OWE-Bench** (**26** open-ended engineering tasks across software, physical modeling, and GPU kernels with **4–18 hour** runtimes; [Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)), `Claude Fable 5.2` consumed an average of **211 million tokens (`$105`/task)** while `GPT-6 Astra` averaged **`$234`/task**. Reporting 81% vs. 78% accuracy without the `$100–$234` denominator hides an order-of-magnitude economic gap.
3. **Stop Signals and External Wait Accounting:** Protocols must specify how an agent declares termination (explicit `submit` tool vs. timeout fallback) and whether wall-clock time spent waiting on compiled builds, Slurm jobs, or external test runners counts against the agent's execution budget.

## The Cost–Accuracy–Latency Trilemma in Production Scaffolds

Public leaderboards optimize accuracy at arbitrary latency, whereas production
engineering lives on a **3D Pareto surface (Correctness × Token Cost × Human-Waiting
Latency)**. Warp's internal benchmark mined from merged pull requests and cloud
transcripts ([Warp on Evals](https://benchmark-radar.org/blog/warp-agent-evals/))
illustrates two counter-intuitive scaffold tradeoffs that static leaderboards miss:

- **Self-Introspection vs. Clean-Context Adversarial Review:** Across **7** hard repository tasks ($\times$ 2 repetitions), adding a separate clean-context adversarial reviewer agent **more than doubled token spend** due to duplicated repo context and multi-round review ping-pong, while a dedicated **self-introspection** pass over the agent's own diff achieved comparable bug-catching accuracy at **under 50% of the cost**.
- **Subagent Search Delegation:** Offloading codebase search to a lightweight subagent (`GPT-5.6 Luna`) simultaneously **improved task accuracy and lowered dollar token cost**, yet inter-agent handoffs stretched median wall-clock latency **2.3×—from `2m 30s` to `5m 50s`**.

Every benchmark report should plot accuracy (with 95% Wilson bands) against log-scale
USD/token cost, report $p50$ and $p95$ wall-clock latency, and score timeouts strictly
as **failures**, never dropped denominators.
