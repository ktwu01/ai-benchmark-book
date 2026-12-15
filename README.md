# Understanding AI Benchmarks: Quantitative Analysis and Evaluation Design

[![CI](https://github.com/ktwu01/ai-benchmark-book/actions/workflows/ci.yml/badge.svg)](https://github.com/ktwu01/ai-benchmark-book/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/ktwu01/ai-benchmark-book?style=social)](https://github.com/ktwu01/ai-benchmark-book)

> [!TIP]
> **Download & Read (12 pages, zero fluff)**
> - **Read Online (Embedded PDF)**: [ktwu01.github.io/ai-benchmark-book](https://ktwu01.github.io/ai-benchmark-book/)
> - **Compiled PDF**: [AI-Benchmark-Book.pdf](AI-Benchmark-Book.pdf) · [Latest Release PDF](https://github.com/ktwu01/ai-benchmark-book/releases/latest/download/AI-Benchmark-Book.pdf)
> - **Read Markdown on GitHub**: Start with the [Preface](chapters/00-preface.md) or jump to any chapter below.
> - **Companion Tools**: Zero-dependency Python calculators in [`calculations/calc.py`](calculations/calc.py) reproduce every number in the book.

A concise, **12-page** open-source monograph on how AI benchmarks work, why they break, and how to design evaluations that last.

Every major AI release arrives with a bar chart—yet a 2-point gain on a 300-item benchmark is mathematically indistinguishable from noise, median benchmark half-life has collapsed from **15.0 to 3.8 months**, an uncalibrated LLM judge can inflate a weak model by **+21.9 percentage points**, and **74.0%** of new levelled benchmarks still test closed-answer exams (L0–L2).

Inspired by first-principles systems books like [*ai-infra-book*](https://github.com/bojieli/ai-infra-book) and [*ai-agent-book*](https://github.com/bojieli/ai-agent-book), this book derives evaluation design quantitatively from probability, experimental design, and empirical evidence from [Benchmark Radar](https://github.com/ktwu01/benchmark-radar) (**3,844** catalog benchmark records across 7 sources; **29,891** discovery artifacts across 41 sources). Every chapter fits on **one page** and revolves around five questions:

**What does it measure? How noisy is it? How fast does it saturate? Can a model cheat it? Does it transfer to real work?**

## Table of Contents

| Page | Chapter | Core Question |
|---:|---|---|
| 1 | [Preface: Why Benchmarks Break](chapters/00-preface.md) | Why do AI benchmarks break, and what five questions catch broken rulers? |
| 2 | [1. Anatomy of an AI Benchmark](chapters/01-measurement-stack.md) | Why is a score never a property of a model alone? |
| 3 | [2. Validity, Reliability, and Decisions](chapters/02-validity-and-decisions.md) | Why can a reliable leaderboard still fail to certify a deployment? |
| 4 | [3. The 13 Levels of AI Benchmarks (L0–L12)](chapters/03-levels-of-benchmarks.md) | What hardest ability does a passing score actually require? |
| 5 | [4. Sample Size, Noise, and Power](chapters/04-sample-size-and-power.md) | How many items distinguish two models—or bound rare failures? |
| 6 | [5. Stochasticity, `pass@k`, and Cost](chapters/05-stochasticity-and-cost.md) | How do `pass@k`, `pass^k`, and compute budgets reshape rankings? |
| 7 | [6. Saturation, Headroom, and Half-Life](chapters/06-saturation-and-half-life.md) | How fast do benchmarks saturate, and what extends their lifespan? |
| 8 | [7. Contamination and Leakage Auditing](chapters/07-contamination-and-leakage.md) | How do models memorize tests, and how do you audit for it? |
| 9 | [8. Verifiers, Rubrics, and LLM Judges](chapters/08-verifiers-and-judges.md) | How much do imperfect judges and defective items distort scores? |
| 10 | [9. Agentic Harnesses & Muddy Simulations](chapters/09-agentic-harnesses.md) | Why do static Q&A rules fail on stateful, muddy simulations? |
| 11 | [10. Authoring Tasks & Evaluation Economics](chapters/10-authoring-and-economics.md) | How do you author frontier tasks, and how do incentives warp boards? |
| 12 | [11. Design Checklist & Living Governance](chapters/11-design-checklist.md) | How do you ship and govern a benchmark that lasts? |

## Who Should Read This

- **New to AI benchmarks:** Read pages 1–4 and page 12 in 15 minutes to build sharp intuition for reading any leaderboard or model card without getting fooled by noise, saturation, or hype.
- **ML engineers & researchers:** Read pages 4–11 and run `calculations/calc.py` on your own evaluation sets to size test splits, bound rare failures, calibrate LLM judges, compute `pass@k` vs. `pass^k`, and author frontier tasks from real trajectories.

## Companion Calculation Tools

[`calculations/calc.py`](calculations/README.md) requires only **Python 3.10+ standard library** (no GPU, no third-party packages):

```bash
git clone https://github.com/ktwu01/ai-benchmark-book.git
cd ai-benchmark-book

# Reproduce every worked table in the 12-page book
python3 calculations/calc.py book-examples

# Required sample size to distinguish 70% vs 73% (unpaired vs paired McNemar)
python3 calculations/calc.py power --p1 0.70 --p2 0.73 --discordance 0.15

# Rare-failure 95% upper confidence bound (0 failures in 1,000 trials -> 0.30%)
python3 calculations/calc.py rare-failure --n 1000 --failures 0

# Rogan-Gladen bias correction for a lenient LLM-as-a-Judge
python3 calculations/calc.py judge --p-obs 0.45 --q1 0.95 --q0 0.70
```

## Local Build & Tests

```bash
# Run unit tests for all formulas and worked examples
python3 -m unittest discover -s tests -v

# Rebuild the exact 12-page PDF from chapters/*.md (requires WeasyPrint)
python3 scripts/build_pdf.py
```

## Ecosystem

- **[Benchmark Radar](https://github.com/ktwu01/benchmark-radar)** — Living database and search engine for 3,000+ catalog benchmarks and 29,000+ discovery artifacts.
- **[Benchmarks' First Exam](https://github.com/ktwu01/benchmark-first-exam)** — The 13-level capability rubric (BFE 1.0, L0–L12).

## License

Licensed under the [Apache License 2.0](LICENSE).
