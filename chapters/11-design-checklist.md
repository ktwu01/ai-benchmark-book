# Chapter 11: Design Checklist & Living Governance

Building a great benchmark is half measurement science and half software governance. John Yang (CS329Z) frames benchmark design as **seven qualities in permanent tension**: *challenging, discriminative, natural, easy to run, easy to verify, interpretable, and durable*. Optimizing one (e.g., extreme hardness) often breaks another (naturalness or ease of verification). Use this 10-point gate before shipping v1.0.

## The 10-Point Benchmark Release Checklist

| # | Gate | Minimum Standard for v1.0 |
|---:|---|---|
| 1 | **Claim & Level** | State the intended decision (compass vs. certificate), BFE level (L0–L12), and split mixed tracks. |
| 2 | **Sample & Bounds** | Size test splits for paired power (`calc.py power`) and rare-failure bounds (`calc.py rare-failure`). |
| 3 | **Pinned Protocol** | Publish versioned prompts, scaffold code, decoding defaults, done-signal, and extraction rules. |
| 4 | **Verifier & Oracle** | Prefer formal/executable verifiers + passing oracle; calibrate LLM judges ($q_1, q_0$, Rogan-Gladen). |
| 5 | **Baselines** | Include random/question-free, strong open-weight, frontier, and (where possible) human baselines. |
| 6 | **Cost & Latency** | Plot accuracy vs. USD/token cost on a 2D Pareto frontier with $p50/p95$ latency and timeout rates. |
| 7 | **Leakage Defense** | Add canary strings, perturbation checks, and either a live cutoff or rotated private split. |
| 8 | **Harness Audit** | Red-team sandbox isolation so agents cannot read hidden tests, git history, or exploit mocks. |
| 9 | **Response Matrix** | Export per-item outcomes (`0/1`) and full provenance; never drop timeouts or unknown dates. |
| 10 | **Retirement Plan** | Define effective ceiling $C_{\text{eff}}$, track headroom $H(t)$, and set a deprecation threshold pre-launch. |

## Living Governance: Treating Benchmarks Like Software

- **Semantic Versioning:** Any edit to items, prompts, containers, or graders bumps the version (`v1.0` → `v1.1` / `v2.0`). Never overwrite scores across versions.
- **Statistical Bug Triage:** Manual review does not scale to 100% of items, yet audits show 15–46% defect rates in major sets. Use response-pattern screening (*Fantastic Bugs*, NeurIPS 2025: 84% precision, 42/50 confirmed defects) to prioritize expert errata reviews and freeze clean point releases.
- **Publish Raw Response Matrices:** Sharing per-item binary outcomes enables paired McNemar tests (2.7× power), IRT diagnostics, and cross-benchmark factor analysis without re-running expensive models.

## Companion Toolkit & Ecosystem

Every quantitative table in this 12-page monograph reproduces with zero dependencies via `calculations/calc.py`:

- **Benchmark Radar** — Living database & search engine: `github.com/ktwu01/benchmark-radar`
- **Benchmarks' First Exam (BFE 1.0)** — The L0–L12 capability rubric: `github.com/ktwu01/benchmark-first-exam`
- **AI Benchmark Book** — Source chapters, PDF, and calculators: `github.com/ktwu01/ai-benchmark-book`
