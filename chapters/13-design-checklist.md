<!-- book-nav-start -->
[← Prev](12-human-oversight-and-provenance.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/13-design-checklist.md) · [Next →](14-benchmarking-benchmarks.md)
<!-- book-nav-end -->

# Chapter 13: Design Checklist, Living Governance, and References

Designing an enduring AI benchmark is half statistical measurement science and half
adversarial software governance. In Stanford CS329Z, John Yang
([What Makes an Agent Benchmark Good?](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/))
frames benchmark architecture as **seven competing qualities in permanent tension**:
*challenging* (static tests lose signal in the `70%–90%` zone), *discriminative* (`0%`
and `100%` teach nothing), *natural* (real workflows, not 200 issues squashed into an
artificial prompt), *easy to run* (frictionless container setup drives adoption), *easy
to verify*, *interpretable* (shipped with a trajectory viewer), and *durable* (resistant
to 3.8-month half-life collapse). Pushing any single quality to an extreme—such as
making tasks unnaturally hard (`0%` pass rate) or using cheap regex graders (`ESM-Bench`
false passes)—breaks the instrument.

Reuel et al.'s *BetterBench* (Stanford, NeurIPS 2024 spotlight,
[arXiv:2411.12990](https://arxiv.org/abs/2411.12990)) turns benchmark quality into an
audit. It defines **46** best practices across the benchmark lifecycle (design,
implementation, documentation, maintenance, and retirement, with criteria for the first
four) and scores **24** AI benchmarks (16 foundation-model and 8 non-foundation-model)
against them. Quality differed widely between benchmarks. Implementation was the weakest
stage, followed by maintenance. Most benchmarks did not report the statistical
significance of their results or let others replicate them easily. The authors publish
a minimum quality-assurance checklist and keep scoring new benchmarks at
[betterbench.stanford.edu](https://betterbench.stanford.edu). Gates 3, 4, and 14 below
cover the two gaps they found most often.

## The 14-Point v1.0 Benchmark Launch Checklist

Before releasing a public benchmark or gating production deployments on an internal eval
suite, verify all 14 gates:

| # | Release Gate | Minimum Quantitative & Engineering Standard |
|---:|---|---|
| 1 | **Decision Claim & BFE Level** | Declare *compass* vs. *certificate* scope (Ch. 2), assign BFE level **L0–L12** via the 10 boundary tests (Ch. 3), and report mixed-level tracks separately. |
| 2 | **Pre-Registered Baselines** | Benchmark trivial heuristics, zero-shot open weights, and human references under identical matched protocols (Ch. 2). |
| 3 | **Statistical Power & Tails** | Size items via paired McNemar power (`calc.py power`), cluster-bootstrap repo CIs ($n_{\text{eff}}$), and bound rare harms via Clopper-Pearson (`calc.py rare-failure`, Ch. 4). |
| 4 | **Pinned Protocol Tuple** | Lock `(version, split, scaffold, token_budget, stop_signal, wait_accounting, verifier_sha)` and break trend lines on any change (Ch. 1, Ch. 5). |
| 5 | **Stochasticity & Frontier** | Report both `pass@k` and `pass^k` (`calc.py passk`) across a 2D/3D Cost–Accuracy–Latency Pareto frontier; count timeouts as failures (Ch. 5). |
| 6 | **Ceiling & Survival Plan** | Estimate defect ceiling $C_{\text{eff}} = 1 - d$ (`calc.py defect-ceiling`), track right-censored survival headroom, and pre-set a 75% deprecation trigger (Ch. 6). |
| 7 | **Contamination Defenses** | Embed canary GUIDs, ship programmatic isomorphic variants (`Putnam-AXIOM` style), and maintain a rolling live cutoff or blinded private hold-out (Ch. 7). |
| 8 | **Independent Spec Authorship** | Prohibit evaluated agents from authoring their own formal specs, unit tests, or grading rubrics (`VeriBench`, `calc.py spec-gap`, Ch. 8). |
| 9 | **Calibrated Verifier & Oracle** | Execute real state checks (never patch-text regexes); ship a 100% CI `oracle`; calibrate LLM judges via Rogan-Gladen (`calc.py judge`) + falsifiable property tests (Ch. 8). |
| 10 | **Zero-Trust Harness Sandbox** | Execute grading outside the agent container, scrub `.git` remotes/logs, ablate B1–B3 guidance (`ASI-Bench`), and log structured crash codes (Ch. 9). |
| 11 | **Trajectory-First Authoring** | Decompose $A = B \to C \to D$ until sub-stages are solvable; manually read pass and fail trajectories to eliminate kernel/cache exploits (Ch. 10). |
| 12 | **Trace-Packed Flywheel** | Persist full tool-call span trees using prefix/tree-aware packing (`calc.py trace-bloat`) and convert production regressions into gated sandbox tests (Ch. 11). |
| 13 | **Provenance & Anti-Slop** | Maintain append-only session evidence ledgers (never rely on Git trailers alone), penalize illegible slop, and attach signed permitted-use safety cases (Ch. 12). |
| 14 | **Item-Level Response Matrix** | Publish raw `Systems × Items` matrices (`0 / 1 / NA`) following Benchmark Radar's *silence rule*—never imputing unknowns or averaging across sources (Ch. 1). |

## Why Some Evals Get Adopted: Jason Wei's Field Test

The 14 gates protect measurement quality. They do not make anyone run the benchmark.
Jason Wei, who built the `MGSM` and `BIG-Bench Hard` evals, defines a successful eval by
use: breakthrough papers report it and the community trusts it
([*Successful language model evals*](https://www.jasonwei.net/blog/evals), 2024). His
examples are `GLUE`/`SuperGLUE`, `MMLU`, `GSM8K`, `MATH`, and `HumanEval`. Each one had a
large paper claim a win on it: BERT on `GLUE`; Gopher, Chinchilla, and Flan-PaLM on
`MMLU`; chain-of-thought prompting on `GSM8K`; Minerva on `MATH`; Codex on `HumanEval`.
Each one also had a score whose meaning a reader could grasp at once, such as solving
grade-school math problems. Wei lists seven ways that evals fail. Each maps to a gate or
quality in this book:

| Failure mode (Wei, 2024) | Example from the post | Where this book handles it |
|---|---|---|
| **Too few examples** | Scores swing between training checkpoints. He suggests at least 1,000 examples, and more for multiple choice. `GPQA` shifts with the prompt, which makes it hard to use. | Gate 3 (Ch. 4) |
| **Wrong labels** | Once `GPT-4` missed a Natural Questions item, the gold answer was more likely wrong than the model, so he stopped using NQ. | Gate 6, defect ceiling $C_{\text{eff}} = 1 - d$ (Ch. 6) |
| **Too complicated** | The first `HELM` had too many metrics and subsets. He cannot name a great eval without a single-number metric. | *Interpretable* (CS329Z, above); Gate 1 (Ch. 2) |
| **Too much work to run** | `BIG-Bench` mixed log-prob and generation tasks that needed different infrastructure, with many large subsets. It gave a lot of signal and gained little traction. | *Easy to run* (CS329Z, above); Gate 10 (Ch. 9) |
| **Task without meaning** | `BIG-Bench Hard` tasks such as movie recommendation and closing parentheses scaled with model size, but a high score supported no claim about intelligence. | Gate 1, content and construct validity (Ch. 2) |
| **Grading errors** | A researcher who disagrees with one grade while debugging may drop the eval. Spend time on answer parsing and on the autograder prompt. | Gate 9 (Ch. 8) |
| **Fast saturation** | `GLUE`/`SuperGLUE` stopped showing large gains. Summarization and translation improved faster than evals for them could be built. | Gate 6 (Ch. 6) |

Three further points from the post reach past measurement quality:

- **Adoption takes work.** Wei offers to run his evals on other teams' models; if their model does well, they promote the eval. `HELM` runs other people's models and publishes the results. Buy-in from managers, who ask their reports to run an eval, is one of the strongest incentives.
- **Pairwise ratings and model-generated evals trade clarity for breadth.** Pairwise human ratings such as LMSYS give one number over a general prompt set and average out item-level noise, but it is unclear how much feel and style count against correctness. He finds model-generated evals finicky and would not risk synthetic data for an eval meant to last.
- **Contamination calls for a public and a private test set.** He cites Chris Manning's proposal to release a public set, keep a private set, and flag models whose scores differ sharply between the two (Gate 7, Ch. 7).

## Living Governance: Statistical Bug Triage and Permitted-Use Renewal

Manual expert audit does not scale linearly to millions of responses, yet unmaintained
benchmarks rot within months. In *Fantastic Bugs and Where to Find Them in AI
Benchmarks* (Truong et al., NeurIPS 2025;
[Why AI Benchmarks Are Broken](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/)),
flagging items with anomalous IRT discrimination—questions that stronger models
consistently fail while weaker models pass—achieved **84% audit precision (`42 of 50`
flagged items across 9 benchmarks confirmed defective)**. Combine IRT anomaly triage
with semantic versioning (`v1.0 → v1.1`), immutable changelog errata, and mandatory
**permitted-use re-certification** whenever base weights, retrieval indices, or MCP tool
permissions change.

## References & Official Citations

1. **Wu, K., Zhang, W., Zhou, J., Han, P., Bao, Q., Shang, E., Wang, J., Wang, J., Xu, W., Lu, S., Li, Y., Mizrahi Celekli, R., Ravshanov, L., Bian, Y., Han, X., Khan, F., & Shi, L.** (2026). *Benchmark Radar: A Living Database and Search Engine for AI Benchmarks and Evaluation*. `arXiv:2609.11115v5` ([arxiv.org/abs/2609.11115](https://arxiv.org/abs/2609.11115); live platform: [benchmark-radar.org](https://benchmark-radar.org); dataset: [huggingface.co/datasets/ktwu01/benchmark-radar](https://huggingface.co/datasets/ktwu01/benchmark-radar)).
2. **Wu, K., Shang, E., Xu, J., & Yang, X.** (2026). *Benchmarks' First Exam: 13 Levels of AI Benchmarks*. `arXiv:2612.02337` ([arxiv.org/abs/2612.02337](https://arxiv.org/abs/2612.02337); [benchmarkfirstexam.com](https://benchmarkfirstexam.com); [benchmark-radar.org/bfe/](https://benchmark-radar.org/bfe/)).
3. **Wu, K., Cao, Y., Mai, G., & Liu, Z.** (2026). *ESM-Bench: A Benchmark for Evaluating Whether AI Agents Understand Earth System Model Physics and Code*. HydroML 2026, `arXiv:2611.28477` ([arxiv.org/abs/2611.28477](https://arxiv.org/abs/2611.28477)); companion **Wu, K.** (2026), *Noah-MP-bench: Are AI-Generated Land Surface Model Changes Physically Consistent?*, Zenodo ([doi.org/10.5281/zenodo.24884493](https://doi.org/10.5281/zenodo.24884493)).
4. **Wu, K., Huang, Z., & Geng, H.** (2026). *What Git Does Not Record: Provenance Legibility in Two AI-Assisted Research Repositories*. NeurIPS 2026 Workshop on AI-Native Academia, `arXiv:2610.28655` ([arxiv.org/abs/2610.28655](https://arxiv.org/abs/2610.28655); [doi.org/10.5281/zenodo.25428518](https://doi.org/10.5281/zenodo.25428518)).
5. **Zhou, J., Sun, Z., Li, B., ..., Wu, K., ..., Shang, E., ..., & Xie, J.** (2026). *ASI-Bench: At the Dawn of Artificial Superintelligence*. `arXiv:2608.17271` ([arxiv.org/abs/2608.17271](https://arxiv.org/abs/2608.17271)).
6. **Xu, W., Li, S., Ye, T., ..., Wu, K., ..., & Zhang, W.** (2026). *ResearchClawBench: A Benchmark for End-to-End Autonomous Scientific Research*. `arXiv:2606.07591` ([arxiv.org/abs/2606.07591](https://arxiv.org/abs/2606.07591)); **Geng, H., Huang, Z., Li, H., Li, W., Wu, K., ..., & Yang, L.** (2026). *ScienceIDE: Turning World's Scientific Codebase into Agent Learnable Environments*. `arXiv:2609.19134` ([arxiv.org/abs/2609.19134](https://arxiv.org/abs/2609.19134)); **Li, X., Hao, Y., Hou, J., ..., Wu, K., ..., & Song, D.** (2026). *MatrAIx: Simulating the World with 8.3 Billion Persona Agents*. `arXiv:2608.04205` ([arxiv.org/abs/2608.04205](https://arxiv.org/abs/2608.04205)).
7. **Benchmark Half-Life & Protocol-Aware Saturation Audit** (`Benchmark Radar v0.16.0`): [github.com/ktwu01/benchmark-half-life-paper](https://github.com/ktwu01/benchmark-half-life-paper); paired with **Zhu, J., & Cat, Z.** (2026), *Benchmarks' Last Exam*, `arXiv:2611.27622` ([arxiv.org/abs/2611.27622](https://arxiv.org/abs/2611.27622); `benchmarks-last-exam.com`).
8. **Foundational Measurement, Statistical & Validity Studies:** **Box, G. E. P.** (1976, *JASA* 71(356), 791–799; 1979, in *Robustness in Statistics*, pp. 201–236); **Rogan, W. J., & Gladen, B.** (1978, *Am. J. Epidemiol.* 107(1), 71–76); **Bessembinder, H.** (2018, *J. Financ. Econ.* 129(3), 440–457); **Recht, B., Roelofs, R., Schmidt, L., & Shankar, V.** (2019, ICML, `arXiv:1902.10811`); **Chen, M., et al.** (2021, `arXiv:2107.03374`); **Madaan, L., et al.** (2024, `arXiv:2406.10229`); **Gulati, A., Miranda, B., et al.** (2025, *Putnam-AXIOM*, ICML, `arXiv:2508.08292`); **Rahman, M. S., Khatoonabadi, S., & Shihab, E.** (2025, `arXiv:2510.26130`); **Starace, G., et al.** (2025, *PaperBench*, `arXiv:2504.01848`); **Truong, S. T., et al.** (2025, *Fantastic Bugs and Where to Find Them in AI Benchmarks*, NeurIPS); **Akhtar, M., Reuel, A., et al.** (2026, *When AI Benchmarks Plateau*, ICML, `arXiv:2602.16763`); **Hardy, M., et al.** (2026, *AI Cartography*, ICML / PMLR v306); **Schaeffer, R., et al.** (2026, `arXiv:2601.04301`); **Desai, U., et al.** (2026, *What AI Benchmarks Actually Measure*, `arXiv:2609.08812`); **Truong, S. T., & Koyejo, S.** (2026, *AI Measurement Science*, Stanford AIMS); **Miranda, B., et al.** (2026, *VeriBench* & *CertJudge*, Stanford PhD Defense `PURL qs076nf2423` / ICML 2026 Workshops).
9. **Benchmark Radar Editorial & Empirical Essays (`benchmark-radar.org/blog/`):**[All Benchmarks Are Wrong, Some Are Useful](https://benchmark-radar.org/blog/all-benchmarks-are-wrong-some-are-useful/) · [15 Agent Eval Techniques](https://benchmark-radar.org/blog/akshay-agent-eval-techniques/) · [Opik's Self-Repairing Harness](https://benchmark-radar.org/blog/akshay-self-repairing-agent-harness/) · [An Index Fund Is the Baseline to Beat](https://benchmark-radar.org/blog/antibearthesis-game-of-money/) · [Warp on Evals](https://benchmark-radar.org/blog/warp-agent-evals/) · [GPT-6.3's Multimodal Side Channels](https://benchmark-radar.org/blog/gpt-6-3-astra-side-channel/) · [Excellence Without a Soul](https://benchmark-radar.org/blog/junxiao-excellence-without-a-soul/) · [PostHog $50M to $100M ARR](https://benchmark-radar.org/blog/posthog-100m-arr/) · [Braintrust: The Observability Agent](https://benchmark-radar.org/blog/braintrust-observability-agent/) · [Preserving Human Understanding](https://benchmark-radar.org/blog/preserving-human-understanding/) · [Stanford CS329Z Benchmark Design](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/) · [Devaluing Your Own Technology](https://benchmark-radar.org/blog/devalue-your-own-tech/) · [The Business Behind the Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/) · [A Survival Guide for the Big Bench Era](https://benchmark-radar.org/blog/big-bench-survival-guide/) · [Levels of Benchmarks](https://benchmark-radar.org/blog/levels-of-benchmarks/) · [Why AI Benchmarks Are Broken (Stanford AIMS)](https://benchmark-radar.org/blog/why-ai-benchmarks-are-broken/).
10. **Wei, J.** (2024, May 24). *Successful language model evals*. Blog post ([jasonwei.net/blog/evals](https://www.jasonwei.net/blog/evals)). Defines eval success by adoption and trust, lists seven failure modes, and records Chris Manning's public/private test-set proposal.
