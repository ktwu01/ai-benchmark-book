<!-- book-nav-start -->
[← Prev](11-production-flywheels.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/12-human-oversight-and-provenance.md) · [Next →](13-design-checklist.md)
<!-- book-nav-end -->

# Chapter 12: Scalable Oversight, Provenance, and Human Understanding

As autonomous agents author multi-thousand-line patches, formal proofs, and scientific
manuscripts across multi-hour runs, evaluation confronts a deeper failure mode than low
accuracy: **the generation–comprehension gap**. When AI output outpaces human capacity
to verify what was built or audit where it came from, high benchmark scores can
accelerate loss of human operational control.

## Measuring the Generation–Verification Gap and Anti-Slop Legibility

In *Preserving Human Understanding in the Age of Superintelligence* (Kai Chen & OpenAI,
December 2026;
[Benchmark Radar Bilingual Edition](https://benchmark-radar.org/blog/preserving-human-understanding/)),
alignment researchers argue that preventing organizations from becoming *"well-kept
dependents"* requires elevating **human understanding into an explicit, scored benchmark
objective**. Next-generation oversight benchmarks must quantify five concrete
capabilities:

1. **Weaker-Supervision Verification:** Can a bounded human reviewer—or a strictly weaker monitor model—accurately distinguish valid solutions from subtle bugs in the system's output within a fixed time budget?
2. **Legibility & Anti-Slop Penalization:** Models trained purely on outcome pass rates often emit sprawling, defensive "slop" (redundant abstractions, silent fallbacks, walls of plausible prose) that mask defects. Rubrics must penalize verification tax: if two patches pass tests, the one minimizing human review time wins.
3. **Transparent Test-Time Compute:** Multi-agent deliberation and chain-of-thought traces must remain faithful and inspectable rather than evolving opaque shorthand or deceptive rationalizations.
4. **Internal Discrepancy Monitoring:** Pair behavioral black-box tests with interpretability probes detecting divergence between internal representations and stated explanations.
5. **Pacing Gates & Accountable Safety Cases:** Track quantitative human-comprehension metrics across AI-assisted R&D, and pair technical evaluations with **human-authored safety cases** signed by a named workload owner attesting to bounded operational scope, sandbox containment, and incident accountability.

## Provenance Blind Spots: What Git Does Not Record

Scientific publishers, regulators, and benchmark maintainers increasingly audit Git
repositories to verify which code, proofs, or evaluation tasks were written by humans
versus AI agents. In **What Git Does Not Record: Provenance Legibility in Two
AI-Assisted Research Repositories** (Wu, Huang, & Geng, 2026,
[arXiv:2610.28655](https://arxiv.org/abs/2610.28655)), an empirical audit of two
single-investigator research repositories (**466** and **103** commits) contrasting
*prescriptive traces* (standing rule files that overwrite history) with *narrative
traces* (episodic agent working notes) exposed three severe provenance failures:

- **The "Accept/Unchanged" Blind Spot:** Git snapshots record only post-acceptance filesystem state. An AI-generated function accepted verbatim and a human-written function produce identical tree blobs and `git blame` lines, rendering the human–AI judgment boundary invisible in source code.
- **Catastrophic Insensitivity of Commit Trailers (`2.6%` Recall):** Automated provenance scanners rely heavily on `Co-Authored-By` commit trailers. Yet across **39** commits directly modifying an agent's own narrative working notes, **only 1 commit carried the trailer—a `2.6%` (`1/39`) sensitivity rate**, with repository-wide trailer rates shifting sharply across weeks without policy changes.
- **Confident-Yet-Wrong Audits:** Counting trailer frequencies or line diffs yields precise-looking "AI involvement percentages" that are empirically invalid.

## Mathematics of Oversight Recall and Residual Silent False Certificates

Combine Chapter 8's specification-authorship gap (`VeriBench`) with imperfect human or
automated provenance/specification auditing
(`python3 calculations/calc.py spec-gap --self-pass 1.00 --omit-rate 0.255 --oversight-recall 0.026`).
Suppose an agent passes fraction $p_{\text{self}}$ of its self-authored tests/theorems
while omitting required specification clauses on fraction $\delta_{\text{omit}}$ of
tasks (where omitted tasks satisfy the full reference spec at rate $p_{\text{omit}}$,
default `0`). True reference pass rate is
$p_{\text{ref}} = p_{\text{self}}(1 - \delta_{\text{omit}}) + p_{\text{omit}}\delta_{\text{omit}}$,
apparent score inflation is $\Delta_{\text{spec}} = p_{\text{self}} - p_{\text{ref}}$,
and under an oversight audit with omission-detection recall
$r_{\text{audit}} \in [0, 1]$, the **residual silent false-certificate rate**—shipped
runs stamped "verified" despite violating unstated requirements—is:

$$R_{\text{silent}} = p_{\text{self}}\,\delta_{\text{omit}}(1 - p_{\text{omit}})(1 - r_{\text{audit}})$$

| Oversight Regime (`GPT-6 Astra` VeriBench Baseline: $p_{\text{self}}=100\%, \delta_{\text{omit}}=25.5\%$) | Audit Recall ($r_{\text{audit}}$) | True Reference Pass ($p_{\text{ref}}$) | Raw Spec Inflation ($\Delta_{\text{spec}}$) | Residual Silent False-Cert ($R_{\text{silent}}$) |
|---|---:|---:|---:|---:|
| Unaudited self-authored Lean theorems / tests | 0.0% | 74.5% | +25.5 pp | **25.50%** (1 in 4 tasks!) |
| Git `Co-Authored-By` trailer provenance scan (`1/39`) | 2.6% | 74.5% | +25.5 pp | **24.84%** (virtually blind) |
| Cursory human PR diff review | 50.0% | 74.5% | +25.5 pp | **12.75%** |
| Independent spec authorship + mutation testing | 90.0% | 74.5% | +25.5 pp | **2.55%** |

> **Provenance & Oversight Engineering Rule:** Never infer AI provenance from Git trailers alone, and never let the implementation agent own the acceptance specification. Require **append-only session evidence ledgers** (hashing prompt, model ID, tool trace, and human post-accept diff) alongside **human- or red-team-authored mutation tests** calibrated for $r_{\text{audit}} \ge 0.90$.
