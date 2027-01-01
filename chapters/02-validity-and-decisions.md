<!-- book-nav-start -->
[← Prev](01-measurement-stack.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/02-validity-and-decisions.md) · [Next →](03-levels-of-benchmarks.md)
<!-- book-nav-end -->

# Chapter 2: Validity, Baselines, and Heavy-Tailed Decisions

An engineering organization can deploy the #1 model from a clean, reproducible public
leaderboard and still suffer immediate operational regressions. Rarely was the benchmark
arithmetic miscalculated; rather, an observation recorded under narrow exam assumptions
was over-interpreted as an unconditional guarantee of real-world workflow performance.

## Compass vs. Certificate

Stanford's **AI Measurement Science (AIMS)** program (Truong & Koyejo, 2026;
[Why AI Benchmarks Are Broken](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/))
draws a bright operational boundary between two roles an evaluation can play:

- **A Compass (Directional R&D Signal):** Orders training checkpoints, ablates architectures, or narrows 40 candidate models down to 3 finalists. When Recht et al. (ICML 2019, `arXiv:1902.10811`) rebuilt fresh ImageNet test sets under matched protocols, absolute top-1 accuracy dropped **11 to 14 percentage points**, yet model rank order transferred cleanly. A compass tolerates level shifts so long as comparative gradients point toward genuine capability gains.
- **A Certificate (Consequential Deployment Authorization):** Approves an AI system for a bounded operational role with real users, data permissions, and failure liabilities. Certification requires calibrated absolute thresholds, abstention under missing or contradictory evidence, tail-risk bounds, and workload-specific human-rework audits. Using a compass as a certificate is the root cause of enterprise AI disillusionment.

## Reliability vs. the Five Dimensions of Validity

**Reliability** measures precision under repetition (across seeds, item samples, or
raters). **Validity** measures whether empirical evidence justifies the *decision claim*
attached to the score. High reliability never implies validity: a deterministic regex or
a verbosity-biased LLM judge can achieve $\kappa > 0.90$ test–retest consistency while
systematically measuring surface formatting rather than task competence.

| Validity Dimension | Core Falsification Question | Documented AI Evaluation Failure |
|---|---|---|
| **1. Content validity** | Do items sample the full target workflow rather than convenient fragments? | Using 20-line standalone function puzzles to claim multi-repo maintenance skill |
| **2. Construct validity** | Does variance reflect the named latent skill rather than format artifacts? | Desai et al. (`arXiv:2609.08812`): benchmarks sharing a *score format* correlate more strongly than benchmarks testing the *same skill* |
| **3. Criterion validity** | Does the score predict an external operational gold standard? | High patch-generation pass rate that *increases* senior engineer review and rollback time |
| **4. External validity** | Does performance survive distribution shift to live messy inputs? | `OWE-Bench` hidden-split accuracy dropping **−18 pp** while model self-estimates stay **+21 pp** overconfident |
| **5. Consequential validity** | What pathologies emerge once labs optimize directly against this metric? | *Benchmaxxing* coding models wrapping broken logic in `try/except` to silence test tracebacks |

In *AI Cartography* (Hardy et al., ICML 2026), factor analysis across **4,000+ models**
on the Open LLM Leaderboard further showed that dozens of nominally distinct benchmark
columns collapse onto a handful of redundant latent factors—giving launch tables the
illusion of broad multi-skill verification.

Leaderboards built on human preference votes can fail in a second way: through who gets
to test and what gets disclosed. In *The Leaderboard Illusion* (Singh et al., 2025,
[arXiv:2504.20879](https://arxiv.org/abs/2504.20879); coauthors from Cohere Labs,
Stanford, Princeton, and other institutions), the authors audited Chatbot Arena
(LMArena) and reported four findings:

- **Selective disclosure.** A few providers tested many private variants before release and could retract scores. Meta tested **27** private variants before the Llama-4 release. Publishing only the best variant biases the public score upward.
- **Unequal sampling.** Proprietary models were sampled in more battles and removed less often than open-weight models.
- **Unequal data access.** Google and OpenAI received an estimated **19.2%** and **20.4%** of all Arena data. **83** open-weight models together received **29.7%**.
- **Overfitting to the arena.** Even limited additional Arena data produced relative gains of up to **112%** on the Arena distribution.

LMArena published a response that disputed several of these points, including the claim
that pre-release testing favored a few providers. The validity lesson holds under either
reading. A ranking supports comparison only if every entrant faces the same sampling and
disclosure rules. Best-of-$N$ private submission adds a selection effect to the score.
Record the number of variants each entrant tested next to its rating, as part of the
protocol tuple (Ch. 1).

## Five Quantitative Laws of Baselines and Heavy-Tailed Returns

Primary-source auditing of financial benchmarking
([An Index Fund Is the Baseline to Beat](https://benchmark-radar.org/blog/antibearthesis-game-of-money/))
exposes five structural measurement laws that transfer directly to AI evaluation design:

1. **Pre-Register the Cheap Baseline:** On December 19, 2007, Warren Buffett pre-registered a 10-year horizon (2008–2017) pitting a low-cost S&P 500 index fund (**+125.8%** cumulative, **8.5%/yr**) against five active funds-of-funds (**0.3%–6.5%/yr**). In AI benchmarks, complex multi-agent scaffolds frequently lose to a pre-registered zero-shot baseline, a BM25 retriever, or a deterministic heuristic—yet papers routinely omit the cheap baseline or tune only the proposed agent.
2. **Matched-Protocol Comparison ("Gap Audits"):** Comparing two strategies across mismatched cash-flow timestamps, context budgets, or tool permissions is meaningless. Every baseline must receive the *identical* input schema, retry budget, wall-clock timeout, and environment snapshot as the flagship agent.
3. **Heavy-Tailed Skewness Defeats Arithmetic Means:** Bessembinder (2018) proved that **4%** of US stocks since 1926—and **2.4%** of **64,000+** global stocks (`$75.7T` net wealth, 1990–2020)—account for 100% of net equity gains above Treasury bills. Enterprise agent workloads exhibit symmetric negative skewness: a model averaging 94% routine accuracy can destroy net workflow value on the **2%–4%** tail of tasks involving irreversible database mutations, security regressions, or runaway `$200+` token loops. *Never summarize a heavy-tailed loss distribution with an unweighted mean alone* ("the six-foot statistician who drowned crossing a stream five feet deep on average").
4. **Reported Return vs. Realized Deployment Return (The Behavior Gap):** Morningstar's *Mind the Gap 2026* documents that US funds earned **9.9%/yr** time-weighted returns while the average invested dollar realized **8.7%/yr**—a **−1.2 pp/yr** (`~$3.8T`) user-interaction gap that widens to **2.2 pp/yr** (`5.8%` vs. `8.0%`) in the most volatile quintile. Analogously, static offline benchmark scores overstate realized user value whenever prompt phrasing sensitivity, multi-turn steering friction, or miscalibrated confidence degrades human–AI interaction (as targeted by longitudinal benchmarks like `FinPerMA`'s 2,994 questions across 276 personas).
5. **Label Unvalidated Rubrics Explicitly:** Any composite index, ad-hoc 1–5 rubric, or heuristic priority formula whose thresholds have not been calibrated against external outcomes must carry an explicit *unvalidated heuristic* disclosure rather than masquerading as a physical measurement scale.
