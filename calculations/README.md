# Companion Calculation Tools

Every quantitative table and worked example in *Understanding AI Benchmarks* (14-chapter v0.2.0 monograph) can be reproduced with Python 3.10+ and **zero external dependencies**.

## Subcommands Overview

| Subcommand | Chapter(s) | Purpose |
|---|---|---|
| `book-examples` | All | Reproduce every worked numerical table across the 14-chapter book |
| `se` | Ch. 4 | Binomial standard error and exact 95% Wilson score confidence interval |
| `power` | Ch. 4 | Sample size per model (unpaired) vs. shared items (paired McNemar test) |
| `rare-failure` | Ch. 4 | Exact one-sided Clopper-Pearson upper confidence bound & Rule of Three (`3/n`) |
| `passk` | Ch. 5 | Exact unbiased capability (`pass@k`) vs. multi-step deployment reliability (`pass^k`) |
| `halflife` | Ch. 6 | Remaining headroom and exponential saturation half-life ($t_{1/2}$) |
| `defect-ceiling` | Ch. 6 | Effective ceiling $C_{\text{eff}} = 1 - d$ and true remaining headroom under item defects |
| `judge` | Ch. 8 | Rogan-Gladen (1978) sensitivity/specificity bias correction + delta-method 95% CI |
| `spec-gap` | Ch. 8, Ch. 12 | Self-authored specification inflation ($\Delta_{\text{spec}}$) and post-audit silent false-certificate risk |
| `trace-bloat` | Ch. 11 | Quadratic $O(T^2)$ context-resending amplification vs. $O(T)$ prefix/tree-packed storage |

## Quickstart

```bash
# Reproduce every worked table in the 14-chapter book
python3 calculations/calc.py book-examples

# Chapter 4: Standard error & 95% Wilson CI for 70% on 300 items
python3 calculations/calc.py se --p 0.70 --n 300

# Chapter 4: Required sample size to distinguish 70% vs 73% (unpaired vs paired McNemar)
python3 calculations/calc.py power --p1 0.70 --p2 0.73 --discordance 0.15

# Chapter 4: Exact 95% upper bound for 0 observed severe failures in 1,000 trials
python3 calculations/calc.py rare-failure --n 1000 --failures 0

# Chapter 5: Capability (pass@k) vs reliability (pass^k)
python3 calculations/calc.py passk --n 16 --c 8 --k 4

# Chapter 6: Benchmark headroom and saturation half-life
python3 calculations/calc.py halflife --s0 40 --s1 85 --ceiling 100 --months 12

# Chapter 6: Effective ceiling & remaining headroom under an item defect rate
python3 calculations/calc.py defect-ceiling --defect-rate 0.15 --observed 0.75

# Chapter 8: Rogan-Gladen bias correction for an LLM-as-a-Judge
python3 calculations/calc.py judge --p-obs 0.72 --q1 0.92 --q0 0.80 --n-test 500 --m1 100 --m0 100

# Chapters 8 & 12: Specification authorship gap & oversight audit residual risk (VeriBench)
python3 calculations/calc.py spec-gap --self-pass 1.00 --omit-rate 0.255 --oversight-recall 0.50

# Chapter 11: O(T^2) trace storage bloat vs. tree-aware prefix packing (281 spans, 88.2% reuse)
python3 calculations/calc.py trace-bloat --turns 281 --avg-turn-kb 10 --reuse-ratio 0.882 --pack-overhead 0.10
```
