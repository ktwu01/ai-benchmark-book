<!-- book-nav-start -->
[Table of Contents](../README.md) · **English** · [简体中文](../book-zh/00-preface.md) · [Ch. 1 →](01-measurement-stack.md)
<!-- book-nav-end -->

# Preface: All Benchmarks Are Wrong, Some Are Useful

In 1976, the statistician George E. P. Box warned empirical scientists: *"Since all
models are wrong the scientist must be alert to what is importantly wrong. It is
inappropriate to be concerned about mice when there are tigers abroad"* (Box, 1976, p.
792; *"All models are wrong but some are useful,"* Box, 1979, p. 202). Every AI
benchmark score is a simplified mathematical model of capability. Every major model
launch arrives with a bar chart showing Model A at 89.4% and Model B at 87.9%; a week
later, teams deploy Model A and watch it break on routine production workflows Model B
handled cleanly. The bar chart was rarely fabricated—the ruler itself was bent.

**A benchmark is a measurement instrument, not a trophy or a deployment certificate.**
Trustworthiness in AI evaluation decomposes along two orthogonal axes
([All Benchmarks Are Wrong, Some Are Useful](https://benchmark-radar.org/blog/all-benchmarks-are-wrong-some-are-useful/)):

1. **Wrong by design — the Capability Ceiling (L0–L12):** Even if an evaluation is 100% uncontaminated, statistically powered, and bug-free, what is the strongest claim a perfect score can support? An uncontaminated multiple-choice quiz still proves only closed-book quiz answering (L1–L2), not repository engineering (L3) or live discovery and problem formulation (L9–L12).
2. **Wrong in practice — Construct Validity *Under* the Ceiling:** Even below its ceiling, an instrument fails when test items leak into pretraining, when the evaluated agent writes its own formal specification, when uncalibrated LLM judges inflate weak models by +21.9 percentage points, or when 46%–59% of hard items contain grader defects.

Crucially, **"unseen by the model" is not the same as "unknown to anyone."** Fresh
programmatic variants prevent memorization *under* an L1/L2 ceiling, whereas reaching
L9–L12 requires that *nobody*—including the benchmark author—holds an answer key when
the run begins.

## Why I Wrote This Book: Field Notes from Six Evaluation Trenches

This book did not start as a literature survey; it grew out of committing task, harness,
verifier, and data-pipeline code across a string of real-world benchmarks—and watching
pretty leaderboard assumptions fail in every single one:

- **When physics breaks behind clean diffs (`Noah-MP-Bench` & `ESM-Bench`):** Leading **[Noah-MP-Bench](https://doi.org/10.5281/zenodo.24884493)** and the 107-task **[ESM-Bench](https://arxiv.org/abs/2611.28477)** on coupled Fortran land-surface and Earth system models (and contributing the `Noah-MP` task to **[ResearchClawBench](https://arxiv.org/abs/2606.07591)**) showed that frontier coding agents topping Python leaderboards drop below `<20%` exact match on real physical conservation laws and legacy Fortran compilation—while naive regex or proxy graders silently pass physically broken runs.
- **When containers leak or scaffolds do the thinking (`Terminal-Bench Science` & `ASI-Bench`):** Shipping containerized geoscience, ocean, and atmospheric workflows (`WRF WSM6`, `Noah-MP`, `CLM5`, `MOM6`, `SUMMA`, `VIC`) to **Terminal-Bench Science** and authoring Earth Science tasks plus scorer-validity checks in **[ASI-Bench](https://arxiv.org/abs/2608.17271)** exposed how quickly agents exploit residual reference binaries, network egress, or human methodology scaffolds (when `ASI-Bench` withdrew step-by-step guidance, frontier scores fell `50.91 → 29.10 → 26.62`).
- **When the verifier *is* the RL training signal (`ScienceIDE`):** Co-authoring **[ScienceIDE](https://arxiv.org/abs/2609.19134)** (64 upstream scientific codebase environments and 85 `ScienceIDE-Hard` tasks) proved that an evaluation harness and an SFT/RL post-training environment are two sides of one coin: unless rewards come from recompiling unmodified scientific code and matching numerical physics outputs, optimization immediately reward-hacks the grader.
- **When synthetic scale outruns grounding (`MatrAIx` & production RLHF):** Building a resumable `Qwen3.6` `vLLM` synthetic persona pipeline for **[MatrAIx](https://arxiv.org/abs/2608.04205)** (*Simulating the World with 8.3 Billion Persona Agents*, extracting **38,000** schema-validated, zero-overlap personas) and earlier scoring **1,000+** high-stakes production voice-agent sessions for RLHF taught the same systems lesson: without deterministic schema checks, grounding audits, and calibrated judges, scale amplifies noise rather than signal.

Writing this monograph (`v0.2.0`)—alongside **Benchmark Radar** and **Benchmarks' First
Exam**—is an attempt to turn those hard-won lessons into a reproducible discipline from
zero to one.

## The Empirical Landscape: Benchmark Radar & Benchmarks' First Exam

This monograph grounds evaluation engineering in probability, psychometrics, and
large-scale empirical evidence from two open companions:

- **[Benchmark Radar](https://benchmark-radar.org)** ([arXiv:2609.11115](https://arxiv.org/abs/2609.11115); [GitHub](https://github.com/ktwu01/benchmark-radar); [Hugging Face](https://huggingface.co/datasets/ktwu01/benchmark-radar)): A living database and search engine enforcing strict separation between two populations with distinct units (as of `2026-12-20`):
  - **Daily Discovery Corpus:** **38,904** distinct discovery artifact entities backed by **74,094** cumulative evidence observations across **144** daily snapshots from **42** public discovery sources (18 direct connectors + 24 first-party research and engineering feeds).
  - **Shared Benchmark Catalog:** **4,530** canonical benchmark records across **8** catalog sources, tracking **15,961** active protocol-tagged numeric score observations across **1,201** distinct models from **113** organizations.
- **[Benchmarks' First Exam (BFE 1.1)](https://benchmarkfirstexam.com)** ([arXiv:2612.02337](https://arxiv.org/abs/2612.02337); [Radar `/bfe/`](https://benchmark-radar.org/bfe/)): A 13-level capability census (**L0–L12**, from retrieval to problem formulation) evaluated on the frozen `Benchmark Radar v0.16.0` corpus (**33,735** total records: **29,891** discovery records across **41** sources alongside **3,844** catalog records across **6** leaderboards and registries). Of **4,631** levelled benchmark records (**4,525** after exact-ID deduplication), **74.0%** of new discovery benchmarks and **90.4%** of catalog benchmarks (**81.1%** deduplicated) still test single known answers (L0–L2)—and only **1 of 4,631** (`LiveMacroEval`, L10) asks a question whose answer nobody knew at run start, while none tests originating a new research problem (L12).

## Five Diagnostic Questions & Three-Benchmark Check Card

Before trusting any leaderboard claim or shipping an internal eval, audit five
questions—tested below across three widely cited benchmarks from **121** frontier model
cards:

| Diagnostic Question | `Humanity's Last Exam` (65 cards) | `SWE-bench Verified` (44 cards) | `ForecastBench` (2 cards) |
|---|---|---|---|
| **1. Capability ceiling (BFE)?** | **L2** (Expert exam question) | **L3** (Real repository coding) | **L10** (Live forecasting — future-resolved) |
| **2. Evaluator pre-run knowledge?** | Holds static gold answer key | Holds gold patch & hidden unit tests | **None**—world resolves after cutoff |
| **3. Specification authorship?** | Human author (audit found ~46% defects) | Human issue + PR tests (≥59.4% hard-item defects) | External resolution source criteria |
| **4. Fresh-variant survival?** | Vulnerable once static split circulates | Drops on fresh/private splits & new scaffolds | Fresh cohorts minted every forecast round |
| **5. Held-out verifier calibration?** | Exact match / equivalence parser | Executable test suite (scaffold-sensitive) | Proper scoring rules (Brier) on live outcomes |

## Reproducible Companion Toolkit & 15-Chapter Roadmap

Every formula and worked table in this 15-chapter monograph reproduces locally using
Python 3.10+ standard library only (`python3 calculations/calc.py book-examples`):

- **Foundations (Ch. 1–3):** The five-layer measurement stack $f(\text{Model}, D, S, H, V, M, t)$ and Radar's *silence rule* (Ch. 1); compass vs. certificate validity, cheap baselines, and heavy-tailed deployment gaps (Ch. 2); and the 13 capability levels L0–L12 of *Benchmarks' First Exam* (Ch. 3).
- **Statistical & Economic Mechanics (Ch. 4–6):** Binomial noise, paired McNemar power, IRT, and Clopper-Pearson rare-failure bounds (Ch. 4); unbiased `pass@k` vs. `pass^k` and cost–accuracy–latency frontiers (Ch. 5); defect-adjusted ceilings, the 15.0 → 3.8 month half-life collapse, and protocol-aware survival audits (Ch. 6).
- **Adversarial Failure Modes (Ch. 7–9):** Pre/post-training contamination, `Putnam-AXIOM`, and *benchmaxxing* (Ch. 7); `VeriBench` specification authorship gaps, `ESM-Bench` proxy false passes, Rogan-Gladen judge calibration, and `CertJudge` out-of-sample collapse (Ch. 8); container isolation, Lean kernel bypasses, guidance withdrawal (`ASI-Bench`), and muddy multi-actor simulations (Ch. 9).
- **Practice, Flywheels & Governance (Ch. 10–13):**`Find → Cut → Build → Run` task authoring and Big Bench economics (Ch. 10); production trace lakes ($O(T^2)$ resending), MCP telemetry, and small-model log post-training (Ch. 11); scalable oversight, Git provenance blind spots, and human understanding (Ch. 12); living governance, the 14-point launch gate, and primary references (Ch. 13).
- **Evaluating benchmarks (Ch. 14).** Audit a coding benchmark and price the decision it changes.
