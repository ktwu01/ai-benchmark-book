# Companion Calculation Tools

Every quantitative table and worked example in *Understanding AI Benchmarks* can be reproduced with Python 3.10+ and **zero external dependencies**.

## Quickstart

```bash
# Reproduce every worked table in the 10-page book
python3 calculations/calc.py book-examples

# Chapter 3: Standard error & 95% Wilson CI for 70% on 300 items
python3 calculations/calc.py se --p 0.70 --n 300

# Chapter 3: Required sample size to distinguish 70% vs 73% (unpaired vs paired McNemar)
python3 calculations/calc.py power --p1 0.70 --p2 0.73 --discordance 0.15

# Chapter 4: Capability (pass@k) vs reliability (pass^k)
python3 calculations/calc.py passk --n 16 --c 8 --k 4

# Chapter 5: Benchmark headroom and saturation half-life
python3 calculations/calc.py halflife --s0 40 --s1 85 --ceiling 100 --months 12

# Chapter 7: Rogan-Gladen bias correction for an LLM-as-a-Judge
python3 calculations/calc.py judge --p-obs 0.72 --q1 0.92 --q0 0.80 --n-test 500 --m1 100 --m0 100
```
