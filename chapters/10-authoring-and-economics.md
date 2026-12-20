<!-- book-nav-start -->
[← Prev](09-agentic-harnesses.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/10-authoring-and-economics.md) · [Next →](11-production-flywheels.md)
<!-- book-nav-end -->

# Chapter 10: Authoring Frontier Tasks & The Big Bench Economy

Most evaluation literature treats benchmarks as exogenous datasets downloaded from
Hugging Face. In practice, **one well-engineered, verifiable frontier task teaches
more—and commands higher market value—than ten thousand synthetic quiz items.**
Understanding how frontier tasks are authored from live trajectories and how
billion-dollar data incentives reshape public leaderboards is essential for every
evaluation engineer.

## The Practitioner's Four-Step Loop: Find → Cut → Build → Run

Synthetic prompt brainstorming rarely challenges frontier agents; `95%` of purely
AI-synthesized daily benchmarks sink with zero community adoption
([Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)). James Zhu's
practitioner manual
([A Survival Guide for the Big Bench Era](https://benchmark-radar.org/blog/big-bench-survival-guide/))
extracts Terminal-Bench-caliber tasks directly from daily `Claude Code` and `Codex`
failure logs:

1. **Find (Mine High-Rework Sessions):** Filter local agent transcripts for four conditions: *(a)* explicit user dissatisfaction followed by a large human-rework diff, *(b)* deep multi-turn tool interaction, *(c)* a pinpointed wrong decision that was **avoidable using only pre-mistake context** (never penalize an agent for missing unstated user preferences added ten turns later), and *(d)* unambiguous inputs and testable acceptance criteria.
2. **Cut (The Task Decomposition Theorem):** Slice the trajectory from the state immediately preceding the wrong decision to the delivery of the defective artifact. **Decomposition rule:** If composite workflow $A = B \to C \to D$ and frontier models still fail $B$, $C$, and $D$ individually, *do not bundle $A$ into an end-to-end zero-pass monster task* (`0%` pass rates yield zero diagnostic or RL gradient signal). Ship $B, C, D$ as standalone tasks first; promote $A$ to a long-horizon integration task only after models pass $B, C, D$ separately yet fail their composition.
3. **Build Environment:** Freeze the pre-cut repository/database state inside a pinned Docker image, strip hints from the natural-language `instruction.md`, and pair a deterministic **100% Oracle** reference script with a binary (`0/1`) or continuous (`0–100`) **Verifier** calibrated against both false negatives (rejecting valid alternatives) and false positives (passing partial hacks).
4. **Run & Read Trajectories:** Execute clean frontier trials and **read every trajectory step by step**. Automated verifiers alone cannot catch "spilled-tea" solutions where a machine rubric awards `5/5` to brittle or unmaintainable output that a human specialist grades `3/5`. *The craft of benchmark engineering is reading trajectories.*

## Industrial Economics of the "Big Bench Theory"

As foundation-model pretraining recipes converge, competitive power shifts to **who
defines the questions and reward environments** ("Verifier's Law"; Aaron Shen,
[Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)):

| Market Actor | Economic Model & Scale (2026) | Structural Distortion / Trap |
|---|---|---|
| **Scarcity of Task Authors** | `Terminal-Bench v4.1` (66 tasks) & `TB-Science` (101 tasks) have **~100+ external contributors globally**; **1** release-grade expert task costs **`$1,000–$2,000`** (`$200K–$500K+` & ≥6 mo per public suite) | Severe human-expert bottleneck (e.g., <200 Tsinghua/PKU Olympiad undergrads able to author fresh IMO-grade items) |
| **Frontier Data Unicorns** | **Mercor** (`$750M` Series D at **`$20B`**, `$1M → $3B` run-rate in 27 mo); **Mechanize** (**`>$1.5B`** Google DeepMind deal in 1 yr); labs spend **`$1B–$2B/yr` each** at >50% vendor margin | Public benchmarks act as loss-leader funnels for private RL environments; **"one fish, many meals"** non-exclusive licensing replaces 3×–5× buyouts as half-lives hit 3.8 mo |
| **Procurement Price Wars** | Domestic price wars slashing expert item pay from `2,000–5,000 RMB` down to **`200 RMB/item`** | **The 200-RMB Squeeze Trap:** drives away real specialists, locking buyers at "70% quality for 1/7 the price" |
| **Independent Referees** | `Artificial Analysis`, `LMArena`, `Vals AI`, `SuperCLUE`, `Sinan` selling `$100K+` blind hold-out contracts (~10× smaller revenue than data vendors) | **The DXOMARK Dilemma:** commercial pressure toward paid "representative subsets" or sponsored vertical leaderboards |

## Neo-Lab Data Strategy and the Human Side of Goodhart's Law

- **Own the Loop, Commoditize N−1 (`Devalue Your Own Tech`):** Weiran Xu ([Devaluing Your Own Technology](https://benchmark-radar.org/blog/devalue-your-own-tech/)) warns startups against buying opaque multi-hand vendor datasets (*"you are what you eat"*—unrecorded failure filtering and synthetic contamination silently cap post-training ceilings). Teams owning real user workflows can deliberately open-release distilled **N−1** capabilities to expand adoption and harvest proprietary **N+1** failure trajectories—turning continuous data production into the new compute moat.
- **Guarding Against "Excellence Without a Soul":** Quantified leaderboards warp researchers as deeply as model weights. Tsinghua PhD researcher Junxiao Yang ([Excellence Without a Soul](https://benchmark-radar.org/blog/junxiao-excellence-without-a-soul/)) diagnoses **the human side of Goodhart's Law**: scholars trained as "excellent sheep" sprint efficiently toward fixed SOTA bullseyes yet suffer acute disorientation when metrics saturate. Great benchmark authors cultivate independent **research taste**—defining problems that matter before a leaderboard exists to validate them.
