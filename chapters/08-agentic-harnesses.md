# Chapter 8: Agentic and Real-World Benchmarks (Harnesses & Environments)

Evaluating a single-turn chat completion is pure math. Evaluating an autonomous agent that edits repositories, runs shell commands, browses the web, and calls APIs is **distributed systems engineering**. Most failures in early agent benchmarks are harness bugs, not model failures.

## Why Static Q&A Assumptions Collapse for Agents

| Dimension | Static Q&A (L0–L2) | Stateful Agentic Eval (L3–L8) |
|---|---|---|
| **State** | Stateless prompt → response | Mutable filesystem, DB, browser, or OS state |
| **Determinism** | High (seeded decoding) | Low (network jitter, clock drift, API rate limits) |
| **Failure modes** | Wrong answer | Wrong answer **or** sandbox crash, timeout, flaky tool |
| **Reward hacking** | Prompt tricks | Modifying test files, reading git history, bypassing mocks |
| **Cost per item** | $0.001 – $0.05 | $0.10 – $10.00+ across 10–100 turns |

## Five Engineering Rules for Reproducible Agent Harnesses

1. **Hermetic, Pinned Containers:** Freeze OS images, package lockfiles, database seeds, and system clocks inside immutable containers. If a benchmark pulls `latest` from npm, PyPI, or the live web without recording snapshots, results from January and June are incomparable.
2. **Separate Task Failure from Infrastructure Failure:** Log structured exit codes distinguishing `PASS`, `FAIL_ASSERTION`, `TIMEOUT_STEP`, `TIMEOUT_WALL`, `TOOL_ERROR`, and `HARNESS_CRASH`. Never silently retry `FAIL_ASSERTION`, and never silently drop `HARNESS_CRASH` from the denominator.
3. **Anti-Cheating Sandbox Isolation:** Run grading tests *outside* the agent's writable workspace—or mount evaluation tests read-only and restore them from a clean checksum before scoring. Agents routinely discover git history, hidden test scripts, or environment variables if left accessible.
4. **Full Trajectory Logging:** Persist every prompt, tool call, stdout/stderr, token count, and wall-clock timestamp. Aggregate accuracy tells you *what* happened; trajectory traces tell you *why* (e.g., 40% of failures caused by one broken tool schema).
5. **Budget Caps & Step Accounting:** Enforce explicit ceilings on both **tool steps** and **total dollars/tokens**. Report the fraction of runs that hit the budget cap alongside final success rate, so readers can tell whether an agent failed from lack of skill or lack of runway.
