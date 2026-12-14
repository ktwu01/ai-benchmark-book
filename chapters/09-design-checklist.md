# Chapter 9: The Benchmark Design Checklist & Living Governance

Building a great benchmark is half scientific design and half product governance. A brilliant test suite with no versioning, no error bars, and no retirement plan degrades into noise within a year. Use this 10-point checklist before releasing v1.0 of any AI benchmark.

## The 10-Point Benchmark Release Checklist

| # | Gate | Minimum Standard for v1.0 |
|---:|---|---|
| 1 | **Scope & Level** | State the exact capability level (BFE L0–L12) and split mixed tracks cleanly. |
| 2 | **Sample Size** | Compute statistical power (`calc.py power`) for your target effect size and cluster structure. |
| 3 | **Pinned Protocol** | Publish versioned prompts, scaffold code, decoding defaults, and exact extraction rules. |
| 4 | **Verifier Quality** | Prefer formal/executable verifiers; if using LLM-as-a-Judge, publish $q_1, q_0$ and Rogan-Gladen CIs. |
| 5 | **Baselines** | Include random/question-free, strong open-weight, frontier, and (where possible) human baselines. |
| 6 | **Cost & Latency** | Report accuracy alongside USD/token cost and $p50/p95$ latency on a 2D Pareto plot. |
| 7 | **Leakage Defense** | Include canary strings, perturbation checks, and either a live cutoff or a private held-out split. |
| 8 | **Harness Audit** | Run an independent red-team pass to verify agents cannot read hidden tests or exploit mocks. |
| 9 | **Full Provenance** | Export every item ID and status; never silently drop timeouts, unknown dates, or unscored rows. |
| 10 | **Retirement Plan** | Define the ceiling $C$, track headroom $H(t)$, and set a deprecation threshold before launch. |

## Living Governance: Treating Benchmarks Like Software

- **Semantic Versioning:** Any change to items, prompts, container images, or grading scripts bumps the version (`v1.0` → `v1.1` or `v2.0`). Never overwrite scores across versions.
- **Public Issue Tracker for Bad Items:** Even expert-authored benchmarks have 2–8% flawed items. Maintain an auditable errata log and freeze clean point releases (e.g., SWE-bench Verified).
- **Publish Raw Per-Item Predictions:** Sharing per-item binary outcomes (`0/1`) enables any researcher to run paired McNemar tests (2.7× more statistical power!) and error-overlap analyses without re-running expensive models.

## Companion Toolkit & Ecosystem

Every formula in this book is implemented in zero-dependency Python inside this repository (`calculations/calc.py`). To explore the live global landscape of 3,000+ catalog benchmarks and 29,000+ discovery artifacts, see:

- **Benchmark Radar** — Living database & search engine: `github.com/ktwu01/benchmark-radar`
- **Benchmarks' First Exam (BFE 1.0)** — The L0–L12 capability rubric: `github.com/ktwu01/benchmark-first-exam`
- **AI Benchmark Book** — Source chapters, PDF, and calculators: `github.com/ktwu01/ai-benchmark-book`
