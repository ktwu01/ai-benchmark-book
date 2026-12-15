# Preface: Why Benchmarks Break (and How to Design Ones That Last)

Every major AI release arrives with a bar chart. Model A scores 89.4% where Model B scored 87.9%. A week later, engineers deploy Model A into production and discover that it fails on tasks Model B handled effortlessly. The bar chart was not necessarily fabricated—the ruler itself was bent.

**A benchmark is a measurement instrument, not a trophy or a deployment certificate.** In physics and systems engineering, you never trust a reading until you know the instrument's resolution, noise floor, calibration drift, and failure modes. In AI, teams routinely compare models across 300-item quizzes without confidence intervals, mix scores across incompatible harnesses, and celebrate near-ceiling numbers on tests whose answers leaked into pretraining years ago.

This **12-page** book is a concise, quantitative field guide to AI evaluation. Grounded in probability, measurement science, and empirical evidence from [Benchmark Radar](https://github.com/ktwu01/benchmark-radar) (**3,844** catalog benchmarks across 7 sources; **29,891** discovery artifacts across 41 sources) and [Benchmarks' First Exam](https://arxiv.org/abs/2612.02337), every chapter fits on **one page**.

## Five Questions for Every Benchmark

Whenever you read a leaderboard—or design an evaluation of your own—ask five questions:

1. **What does it actually measure?** (Which capability level, construct, scaffold, and verifier?)
2. **How noisy is the number?** (Sample size, paired power, cluster effect, and rare-failure bounds?)
3. **How fast does it saturate?** (Effective ceiling after defects, remaining headroom, and half-life?)
4. **Can a model pass without the skill?** (Contamination, benchmaxxing, or uncalibrated judge bias?)
5. **Does it transfer to real work?** (Cost-normalized reliability under stateful, muddy execution?)

## How to Use This Book

Every table and worked calculation can be reproduced—or re-run with your own model and dataset parameters—using the zero-dependency companion tool: `python3 calculations/calc.py book-examples`.

| Page | Chapter | Core Question |
|---:|---|---|
| 1 | **Preface** | Why do AI benchmarks break, and what five questions catch broken rulers? |
| 2 | **1. The Measurement Stack** | Why is a score never a property of a model alone? |
| 3 | **2. Validity & Decisions** | Why can a reliable leaderboard still fail to certify a deployment? |
| 4 | **3. Thirteen Levels (L0–L12)** | What hardest ability does a passing score actually require? |
| 5 | **4. Sample Size & Power** | How many items distinguish two models—or bound rare failures? |
| 6 | **5. Stochasticity & Cost** | How do `pass@k`, `pass^k`, and compute budgets reshape rankings? |
| 7 | **6. Headroom & Half-Life** | How fast do benchmarks saturate, and what extends their lifespan? |
| 8 | **7. Contamination & Leakage** | How do models memorize tests, and how do you audit for it? |
| 9 | **8. Verifiers & LLM Judges** | How much do imperfect judges and defective items distort scores? |
| 10 | **9. Agentic Harnesses** | Why do static Q&A rules fail on stateful, muddy simulations? |
| 11 | **10. Authoring & Economics** | How do you author frontier tasks, and how do incentives warp boards? |
| 12 | **11. Design Checklist** | How do you ship and govern a benchmark that lasts? |
