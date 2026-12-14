#!/usr/bin/env python3
"""Companion quantitative calculator for Understanding AI Benchmarks.

Zero external dependencies (Python 3.10+ standard library only).
Reproduces every formula and worked example in the 10-page book.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass


def wilson_ci(p: float, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Return 95% (or custom z) Wilson score confidence interval for proportion p."""
    if n <= 0:
        raise ValueError("n must be positive")
    if not (0.0 <= p <= 1.0):
        raise ValueError("p must be in [0, 1]")
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p)) / n + (z * z) / (4.0 * n * n))
    return max(0.0, center - half), min(1.0, center + half)


@dataclass
class SEResult:
    p: float
    n: int
    se: float
    ci95_low: float
    ci95_high: float
    half_width_pp: float


def compute_se(p: float, n: int) -> SEResult:
    se = math.sqrt(p * (1.0 - p) / n)
    lo, hi = wilson_ci(p, n)
    return SEResult(
        p=p,
        n=n,
        se=se,
        ci95_low=lo,
        ci95_high=hi,
        half_width_pp=100.0 * (hi - lo) / 2.0,
    )


@dataclass
class PowerResult:
    p1: float
    p2: float
    delta_pp: float
    alpha: float
    power: float
    discordance: float
    n_unpaired: int
    n_paired: int
    speedup_ratio: float


def _norm_ppf(prob: float) -> float:
    """Acklam's rational approximation for standard normal inverse CDF."""
    if not (0.0 < prob < 1.0):
        raise ValueError("prob must be in (0, 1)")
    a = (
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577518672690e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    )
    b = (
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    )
    c = (
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464968e00,
        2.938163982698783e00,
    )
    d = (
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    )
    plow, phigh = 0.02425, 1.0 - 0.02425
    if prob < plow:
        q = math.sqrt(-2.0 * math.log(prob))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    if prob > phigh:
        q = math.sqrt(-2.0 * math.log(1.0 - prob))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    q = prob - 0.5
    r = q * q
    return (
        (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q
    ) / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)


def compute_power(
    p1: float,
    p2: float,
    alpha: float = 0.05,
    power: float = 0.80,
    discordance: float = 0.15,
) -> PowerResult:
    """Compute required sample size per model (unpaired) vs shared items (paired McNemar)."""
    delta = abs(p2 - p1)
    if delta <= 0:
        raise ValueError("p1 and p2 must differ")
    if discordance < delta:
        raise ValueError(
            f"discordance ({discordance}) cannot be smaller than |p2 - p1| ({delta:.4f})"
        )
    z_alpha = _norm_ppf(1.0 - alpha / 2.0)
    z_beta = _norm_ppf(power)

    p_bar = 0.5 * (p1 + p2)
    num_unpaired = (
        z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar))
        + z_beta * math.sqrt(p1 * (1.0 - p1) + p2 * (1.0 - p2))
    ) ** 2
    n_unpaired = math.ceil(num_unpaired / (delta * delta))

    # Paired McNemar sample size: n = (z_a * sqrt(d) + z_b * sqrt(d - delta^2))^2 / delta^2
    num_paired = (
        z_alpha * math.sqrt(discordance)
        + z_beta * math.sqrt(max(1e-12, discordance - delta * delta))
    ) ** 2
    n_paired = math.ceil(num_paired / (delta * delta))

    return PowerResult(
        p1=p1,
        p2=p2,
        delta_pp=round(delta * 100.0, 3),
        alpha=alpha,
        power=power,
        discordance=discordance,
        n_unpaired=n_unpaired,
        n_paired=n_paired,
        speedup_ratio=round(n_unpaired / n_paired, 2),
    )


@dataclass
class PassKResult:
    n: int
    c: int
    k: int
    pass_at_k: float
    pass_pow_k: float


def compute_passk(n: int, c: int, k: int) -> PassKResult:
    """Exact unbiased pass@k (Chen et al. 2021) and pass^k reliability."""
    if not (0 <= c <= n) or k <= 0 or k > n:
        raise ValueError("Require 0 <= c <= n and 1 <= k <= n")
    if n - c < k:
        pass_at_k = 1.0
    else:
        pass_at_k = 1.0 - (math.comb(n - c, k) / math.comb(n, k))
    p = c / n
    pass_pow_k = p**k
    return PassKResult(n=n, c=c, k=k, pass_at_k=pass_at_k, pass_pow_k=pass_pow_k)


@dataclass
class HalfLifeResult:
    s0: float
    s1: float
    ceiling: float
    months: float
    headroom_start: float
    headroom_end: float
    gap_closed_frac: float
    half_life_months: float | None


def compute_halflife(s0: float, s1: float, ceiling: float, months: float) -> HalfLifeResult:
    """Estimate benchmark headroom and exponential half-life (time to close half the gap)."""
    if months <= 0:
        raise ValueError("months must be positive")
    h0 = ceiling - s0
    h1 = ceiling - s1
    if h0 <= 0:
        raise ValueError("ceiling must be strictly greater than s0")
    gap_closed = (h0 - h1) / h0
    if h1 <= 0:
        half_life = 0.0
    elif h1 >= h0:
        half_life = None
    else:
        lam = -math.log(h1 / h0) / months
        half_life = math.log(2.0) / lam
    return HalfLifeResult(
        s0=s0,
        s1=s1,
        ceiling=ceiling,
        months=months,
        headroom_start=round(h0, 4),
        headroom_end=round(h1, 4),
        gap_closed_frac=round(gap_closed, 4),
        half_life_months=None if half_life is None else round(half_life, 2),
    )


@dataclass
class JudgeResult:
    p_obs: float
    q1_tpr: float
    q0_tnr: float
    p_corrected: float
    bias_pp: float
    ci95_low: float | None
    ci95_high: float | None


def compute_judge(
    p_obs: float,
    q1: float,
    q0: float,
    n_test: int = 500,
    m1_pos: int = 100,
    m0_neg: int = 100,
) -> JudgeResult:
    """Rogan-Gladen (1978) bias correction for an imperfect LLM-as-a-Judge.

    Given observed pass rate p_obs, judge sensitivity q1 = P(J=1|Y=1),
    and specificity q0 = P(J=0|Y=0), recovers true pass rate:
        p_true = (p_obs + q0 - 1) / (q1 + q0 - 1)
    and propagates variance from both test set (n_test) and calibration set (m1, m0).
    """
    denom = q1 + q0 - 1.0
    if denom <= 0:
        raise ValueError("Judge is no better than random (q1 + q0 <= 1)")
    p_corr = (p_obs + q0 - 1.0) / denom
    p_clamped = max(0.0, min(1.0, p_corr))

    # Delta-method variance including calibration uncertainty (Lee et al. / Rogan-Gladen)
    var_obs = p_obs * (1.0 - p_obs) / n_test
    var_q1 = q1 * (1.0 - q1) / m1_pos
    var_q0 = q0 * (1.0 - q0) / m0_neg
    var_p = (var_obs + (p_clamped**2) * var_q1 + ((1.0 - p_clamped) ** 2) * var_q0) / (
        denom * denom
    )
    se = math.sqrt(max(0.0, var_p))
    z = 1.959963984540054
    lo = max(0.0, p_clamped - z * se)
    hi = min(1.0, p_clamped + z * se)
    return JudgeResult(
        p_obs=p_obs,
        q1_tpr=q1,
        q0_tnr=q0,
        p_corrected=round(p_clamped, 4),
        bias_pp=round((p_obs - p_clamped) * 100.0, 2),
        ci95_low=round(lo, 4),
        ci95_high=round(hi, 4),
    )


def print_book_examples() -> None:
    """Print every worked numerical example referenced in the 10-page book."""
    print("# Worked Examples in Understanding AI Benchmarks\n")

    print("## Ch. 3 — Binomial SE & 95% Wilson CI (at p = 0.70)")
    print("| n | SE (pp) | 95% CI | Half-width (pp) |")
    print("|---:|---:|---:|---:|")
    for n in (100, 300, 1000, 3000):
        r = compute_se(0.70, n)
        print(
            f"| {n} | {r.se*100:.2f} | [{r.ci95_low*100:.1f}%, {r.ci95_high*100:.1f}%] | ±{r.half_width_pp:.2f} |"
        )

    print("\n## Ch. 3 — Sample Size: Unpaired vs. Paired (McNemar, d=0.15, 80% power, alpha=0.05)")
    print("| Comparison | Delta | Unpaired n | Paired n (d=0.15) | Paired Speedup |")
    print("|---|---:|---:|---:|---:|")
    for p1, p2 in ((0.70, 0.75), (0.70, 0.73), (0.70, 0.71)):
        r = compute_power(p1, p2, discordance=0.15)
        print(
            f"| {int(p1*100)}% vs {int(p2*100)}% | {r.delta_pp:.0f} pp | {r.n_unpaired:,} | {r.n_paired:,} | {r.speedup_ratio:.1f}x |"
        )

    print("\n## Ch. 4 — Capability (pass@k) vs. Reliability (pass^k) at n=16, c=8 (p=50%)")
    print("| k | pass@k | pass^k |")
    print("|---:|---:|---:|")
    for k in (1, 2, 4, 8):
        r = compute_passk(16, 8, k)
        print(f"| {k} | {r.pass_at_k*100:.1f}% | {r.pass_pow_k*100:.2f}% |")

    print("\n## Ch. 5 — Headroom & Half-Life Examples (Ceiling = 100%)")
    print("| Scenario | s0 -> s1 | Months | Gap Closed | Half-Life (mo) |")
    print("|---|---|---:|---:|---:|")
    for name, s0, s1, mo in (
        ("Fast saturation (quiz)", 40.0, 85.0, 12.0),
        ("Moderate coding bench", 20.0, 60.0, 12.0),
        ("Frontier open-ended", 10.0, 28.0, 12.0),
    ):
        r = compute_halflife(s0, s1, 100.0, mo)
        print(
            f"| {name} | {s0:.0f}% -> {s1:.0f}% | {mo:.0f} | {r.gap_closed_frac*100:.1f}% | {r.half_life_months:.1f} |"
        )

    print("\n## Ch. 7 — LLM-as-a-Judge Bias Correction (Rogan-Gladen, n=500, m1=m0=100)")
    print("| Observed p_hat | q1 (TPR) | q0 (TNR) | Corrected p | Raw Bias | 95% CI |")
    print("|---:|---:|---:|---:|---:|---:|")
    for p_obs, q1, q0 in ((0.45, 0.95, 0.70), (0.72, 0.92, 0.80), (0.85, 0.95, 0.70)):
        r = compute_judge(p_obs, q1, q0, n_test=500, m1_pos=100, m0_neg=100)
        print(
            f"| {p_obs*100:.1f}% | {q1:.2f} | {q0:.2f} | {r.p_corrected*100:.1f}% | {r.bias_pp:+.1f} pp | [{r.ci95_low*100:.1f}%, {r.ci95_high*100:.1f}%] |"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="calc.py",
        description="Quantitative benchmark calculators for Understanding AI Benchmarks.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_se = sub.add_parser("se", help="Binomial standard error and 95%% Wilson CI.")
    p_se.add_argument("--p", type=float, required=True, help="Observed accuracy in [0, 1].")
    p_se.add_argument("--n", type=int, required=True, help="Number of benchmark items.")

    p_pow = sub.add_parser("power", help="Sample size for unpaired vs. paired comparison.")
    p_pow.add_argument("--p1", type=float, required=True, help="Baseline accuracy in [0, 1].")
    p_pow.add_argument("--p2", type=float, required=True, help="Candidate accuracy in [0, 1].")
    p_pow.add_argument("--alpha", type=float, default=0.05)
    p_pow.add_argument("--power", type=float, default=0.80)
    p_pow.add_argument(
        "--discordance",
        type=float,
        default=0.15,
        help="Fraction of items where the two models disagree (must be >= |p2 - p1|).",
    )

    p_pk = sub.add_parser("passk", help="Unbiased pass@k and pass^k reliability.")
    p_pk.add_argument("--n", type=int, required=True, help="Total rollouts per item.")
    p_pk.add_argument("--c", type=int, required=True, help="Correct rollouts per item.")
    p_pk.add_argument("--k", type=int, required=True, help="Evaluation k (1 <= k <= n).")

    p_hl = sub.add_parser("halflife", help="Benchmark headroom and saturation half-life.")
    p_hl.add_argument("--s0", type=float, required=True, help="Initial score.")
    p_hl.add_argument("--s1", type=float, required=True, help="Later score.")
    p_hl.add_argument("--ceiling", type=float, default=100.0, help="Score ceiling.")
    p_hl.add_argument("--months", type=float, required=True, help="Elapsed months.")

    p_j = sub.add_parser("judge", help="Rogan-Gladen bias correction for LLM-as-a-Judge.")
    p_j.add_argument("--p-obs", type=float, required=True, help="Observed judge pass rate.")
    p_j.add_argument("--q1", type=float, required=True, help="Judge sensitivity / TPR.")
    p_j.add_argument("--q0", type=float, required=True, help="Judge specificity / TNR.")
    p_j.add_argument("--n-test", type=int, default=500, help="Test set size.")
    p_j.add_argument("--m1", type=int, default=100, help="Positive gold calibration items.")
    p_j.add_argument("--m0", type=int, default=100, help="Negative gold calibration items.")

    sub.add_parser("book-examples", help="Reproduce every worked table in the book.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.cmd == "se":
        print(json.dumps(asdict(compute_se(args.p, args.n)), indent=2))
    elif args.cmd == "power":
        print(
            json.dumps(
                asdict(
                    compute_power(
                        args.p1,
                        args.p2,
                        alpha=args.alpha,
                        power=args.power,
                        discordance=args.discordance,
                    )
                ),
                indent=2,
            )
        )
    elif args.cmd == "passk":
        print(json.dumps(asdict(compute_passk(args.n, args.c, args.k)), indent=2))
    elif args.cmd == "halflife":
        print(
            json.dumps(
                asdict(compute_halflife(args.s0, args.s1, args.ceiling, args.months)),
                indent=2,
            )
        )
    elif args.cmd == "judge":
        print(
            json.dumps(
                asdict(
                    compute_judge(
                        args.p_obs,
                        args.q1,
                        args.q0,
                        n_test=args.n_test,
                        m1_pos=args.m1,
                        m0_neg=args.m0,
                    )
                ),
                indent=2,
            )
        )
    elif args.cmd == "book-examples":
        print_book_examples()
    return 0


if __name__ == "__main__":
    sys.exit(main())
