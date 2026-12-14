# Preface: Why Benchmarks Break (and How to Design Ones That Last)

Every major AI release arrives with a bar chart. Model A scores 89.4% where Model B scored 87.9%. A week later, engineers deploy Model A into production and discover that it fails on tasks Model B handled effortlessly. The bar chart was not necessarily fabricated—the ruler itself was bent.

**A benchmark is a measurement instrument, not a trophy.** In physics and systems engineering, you never trust a reading until you know the instrument's resolution, noise floor, calibration drift, and failure modes. In AI, teams routinely compare models across 300-item quizzes without confidence intervals, mix scores from different prompts and test versions, and celebrate near-ceiling numbers on tasks whose answers leaked into pretraining years ago.

This 10-page book is a concise, quantitative field guide to AI evaluation. Inspired by first-principles systems monographs, it treats evaluation as an engineering discipline grounded in probability, experimental design, and empirical data from [Benchmark Radar](https://github.com/ktwu01/benchmark-radar) (3,844 catalog benchmark records across 7 sources and 29,891 discovery artifacts across 41 sources).

## Five Questions for Every Benchmark

Whenever you read a leaderboard—or design an evaluation of your own—ask five questions:

1. **What does it actually measure?** (Which capability level, under which scaffold and verifier?)
2. **How noisy is the number?** (What is the sample size, standard error, and paired power?)
3. **How fast does it saturate?** (What is the remaining headroom and saturation half-life?)
4. **Can a model pass without the skill?** (Contamination, template shortcuts, or judge bias?)
5. **Does it transfer to real work?** (Cost-normalized reliability under stateful execution?)

## How to Use This Book

Each chapter occupies **one page** in the compiled PDF and answers one core design question. Every table and worked calculation can be reproduced—or re-run with your own model and dataset parameters—using the zero-dependency companion tool:

```bash
python3 calculations/calc.py book-examples
```

| Page | Chapter | Core Question |
|---:|---|---|
| 1 | **Preface** | Why do AI benchmarks break, and what five questions catch broken rulers? |
| 2 | **1. The Measurement Stack** | Why is a score never a property of a model alone? |
| 3 | **2. Thirteen Levels (L0–L12)** | What hardest ability does a passing score actually require? |
| 4 | **3. Sample Size & Power** | How many items do you need to tell two models apart? |
| 5 | **4. Stochasticity & Cost** | How do `pass@k`, `pass^k`, and compute budgets reshape rankings? |
| 6 | **5. Headroom & Half-Life** | How long does a benchmark stay useful before saturating? |
| 7 | **6. Contamination & Leakage** | How do models memorize tests, and how do you audit for it? |
| 8 | **7. Verifiers & LLM Judges** | How much does an imperfect judge distort a leaderboard? |
| 9 | **8. Agentic Harnesses** | Why do static Q&A rules fail on stateful, multi-turn agents? |
| 10 | **9. Design Checklist** | How do you ship and govern a benchmark that lasts? |
