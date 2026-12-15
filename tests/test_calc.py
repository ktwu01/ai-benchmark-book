"""Unit tests verifying every quantitative formula and worked example in the book."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "calculations"))

import calc  # noqa: E402


class TestBookCalculations(unittest.TestCase):
    def test_se_and_wilson_ci(self) -> None:
        r300 = calc.compute_se(0.70, 300)
        self.assertAlmostEqual(r300.se * 100, 2.65, places=2)
        self.assertAlmostEqual(r300.ci95_low * 100, 64.6, places=1)
        self.assertAlmostEqual(r300.ci95_high * 100, 74.9, places=1)

    def test_paired_vs_unpaired_power(self) -> None:
        r = calc.compute_power(0.70, 0.73, discordance=0.15)
        self.assertEqual(r.n_unpaired, 3554)
        self.assertEqual(r.n_paired, 1306)
        self.assertAlmostEqual(r.speedup_ratio, 2.72, places=1)

    def test_passk_and_pass_pow_k(self) -> None:
        r4 = calc.compute_passk(16, 8, 4)
        self.assertAlmostEqual(r4.pass_at_k * 100, 96.2, places=1)
        self.assertAlmostEqual(r4.pass_pow_k * 100, 6.25, places=2)

        r8 = calc.compute_passk(16, 8, 8)
        self.assertAlmostEqual(r8.pass_at_k * 100, 100.0, places=1)
        self.assertAlmostEqual(r8.pass_pow_k * 100, 0.39, places=2)

    def test_halflife(self) -> None:
        r_fast = calc.compute_halflife(40.0, 85.0, 100.0, 12.0)
        self.assertAlmostEqual(r_fast.gap_closed_frac, 0.75, places=4)
        self.assertAlmostEqual(r_fast.half_life_months, 6.0, places=1)

        r_mod = calc.compute_halflife(20.0, 60.0, 100.0, 12.0)
        self.assertAlmostEqual(r_mod.half_life_months, 12.0, places=1)

    def test_rogan_gladen_judge_correction(self) -> None:
        r = calc.compute_judge(0.45, 0.95, 0.70, n_test=500, m1_pos=100, m0_neg=100)
        self.assertAlmostEqual(r.p_corrected * 100, 23.1, places=1)
        self.assertAlmostEqual(r.bias_pp, 21.9, places=1)

    def test_rare_failure_upper_bound(self) -> None:
        r1000 = calc.compute_rare_failure(1000, failures=0, confidence=0.95)
        self.assertAlmostEqual(r1000.upper_bound_pct, 0.299, places=2)
        self.assertAlmostEqual(r1000.rule_of_three_pct, 0.30, places=2)

        r100_1 = calc.compute_rare_failure(100, failures=1, confidence=0.95)
        self.assertAlmostEqual(r100_1.upper_bound_pct, 4.656, places=2)
        self.assertIsNone(r100_1.rule_of_three_pct)

    def test_defect_ceiling(self) -> None:
        r = calc.compute_defect_ceiling(0.15, 0.75)
        self.assertAlmostEqual(r.effective_ceiling_pct, 85.0, places=2)
        self.assertAlmostEqual(r.remaining_headroom_pct, 10.0, places=2)

    def test_cli_book_examples(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "calculations" / "calc.py"), "book-examples"],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("Understanding AI Benchmarks", proc.stdout)
        self.assertIn("23.1%", proc.stdout)
        self.assertIn("3,554", proc.stdout)
        self.assertIn("0.30%", proc.stdout)

    def test_twelve_chapters_present(self) -> None:
        chapters = sorted((ROOT / "chapters").glob("*.md"))
        self.assertEqual(len(chapters), 12)


if __name__ == "__main__":
    unittest.main()
