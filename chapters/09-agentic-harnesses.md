# Chapter 9: Agentic Harnesses & Muddy Simulations

Evaluating a single-turn completion is pure statistics. Evaluating an autonomous agent that edits repos, runs shells, browses the web, and calls APIs is **distributed systems engineering**. Most early agent benchmark failures are harness bugs, not model failures.

## From Sterile Exam Room to Muddy Simulation

Static Q&A tests clean reasoning under ideal, undisturbed context. Frontier agent benchmarks (L3–L8) are shifting toward **muddy simulations**—injecting real-world friction, partial observability, noisy intranets, and conflicting information (e.g., SWE-CoWork placing an agent across 101 repos with 26 simulated colleagues):

| Dimension | Static Q&A (L0–L2) | Stateful Agentic Eval (L3–L8) |
|---|---|---|
| **State & Fidelity** | Stateless prompt → response | Mutable FS/DB/OS; live vs. simulated clone tradeoffs |
| **Determinism** | High (seeded decoding) | Low (network jitter, clock drift, API rate limits) |
| **Failure modes** | Wrong answer | Wrong answer **or** crash, timeout, flaky tool |
| **Reward hacking** | Prompt tricks | Editing tests, reading git history, tampering with graders |
| **Cost per item** | $0.001 – $0.05 | $0.10 – $200+ across 10–500 turns (e.g., OWE-Bench) |

## Task Formulation vs. Evaluation Protocol

Following CS329Z, specify both halves explicitly—**anything left unfixed is what runners will vary**:

- **Task formulation:** (1) *Problem statement* (tightly specified → under-specified → open-ended), (2) *Environment* (terminal, VM, browser, simulator—ensure the task actually requires the full environment), and (3) *Verification* (grade final state, e.g., DB state in $\tau$-bench, not just surface text).
- **Evaluation protocol:** Temperature, turn/dollar budget, scaffold/harness, attempt count & aggregation, how an agent signals **"done"**, and whether waiting on external jobs counts against the clock.

## Five Engineering Rules for Reproducible Harnesses

1. **Hermetic, Pinned Containers:** Freeze OS images, lockfiles, DB seeds, and clocks in immutable Docker containers. Never pull `latest` unrecorded.
2. **Separate Task vs. Infrastructure Failure:** Log structured codes (`PASS`, `FAIL_ASSERTION`, `TIMEOUT_STEP`, `TIMEOUT_WALL`, `TOOL_ERROR`, `HARNESS_CRASH`). Never silently retry assertions or drop crashes from the denominator.
3. **Anti-Cheating Sandbox Isolation:** Run grading outside the agent's writable workspace, mount tests read-only, and verify checksums before scoring.
4. **Ship an Oracle Solution:** Every task must include a full-marks reference solution proving solvability inside the exact container.
5. **Log Full Trajectories & Budget Caps:** Persist every tool call, stdout/stderr, token count, and wall-clock timestamp; report the fraction of runs hitting step or dollar caps alongside accuracy.
