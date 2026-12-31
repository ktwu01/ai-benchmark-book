"""Unit tests verifying every quantitative formula and worked example in the book."""

from __future__ import annotations

import json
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

    def test_trace_bloat(self) -> None:
        # 281-span coding-agent trace with 88.2% prefix reuse and 10% packing metadata overhead
        r281 = calc.compute_trace_bloat(
            turns=281, avg_turn_kb=10.0, reuse_ratio=0.882, pack_overhead=0.10
        )
        self.assertEqual(r281.unique_payload_bytes, 281 * 10 * 1024)
        self.assertAlmostEqual(r281.amplification_factor, 124.48, places=2)
        self.assertAlmostEqual(r281.packed_compression_ratio, 113.16, places=2)
        self.assertGreater(r281.naive_bytes, r281.packed_bytes * 100)

        # Single-turn or zero-reuse edge cases remain O(T) with 1.0x amplification
        r1 = calc.compute_trace_bloat(turns=1, avg_turn_kb=8.0, reuse_ratio=1.0, pack_overhead=0.0)
        self.assertEqual(r1.amplification_factor, 1.0)
        self.assertEqual(r1.packed_compression_ratio, 1.0)

        r_noreuse = calc.compute_trace_bloat(
            turns=50, avg_turn_kb=4.0, reuse_ratio=0.0, pack_overhead=0.25
        )
        self.assertEqual(r_noreuse.amplification_factor, 1.0)
        self.assertAlmostEqual(r_noreuse.packed_compression_ratio, 0.80, places=2)

        with self.assertRaises(ValueError):
            calc.compute_trace_bloat(turns=0)
        with self.assertRaises(ValueError):
            calc.compute_trace_bloat(turns=10, reuse_ratio=1.2)

    def test_spec_gap(self) -> None:
        # VeriBench GPT-6 Astra: 100% own theorems proved, 25.5% omitted reference clauses
        r_astra = calc.compute_spec_gap(
            self_pass=1.00, omit_rate=0.255, oversight_recall=0.0
        )
        self.assertAlmostEqual(r_astra.true_ref_pass_pct, 74.5, places=2)
        self.assertAlmostEqual(r_astra.spec_inflation_pp, 25.5, places=2)
        self.assertAlmostEqual(r_astra.residual_false_cert_pct, 25.5, places=2)

        # With Git trailer recall (2.6%) vs structured spec audit (90% recall)
        r_git = calc.compute_spec_gap(
            self_pass=1.00, omit_rate=0.255, oversight_recall=0.026
        )
        self.assertAlmostEqual(r_git.residual_false_cert_pct, 24.84, places=2)

        r_audited = calc.compute_spec_gap(
            self_pass=1.00, omit_rate=0.255, oversight_recall=0.90, omit_pass=0.20
        )
        self.assertAlmostEqual(r_audited.true_ref_pass_pct, 79.6, places=2)
        self.assertAlmostEqual(r_audited.spec_inflation_pp, 20.4, places=2)
        self.assertAlmostEqual(r_audited.residual_false_cert_pct, 2.04, places=2)

        with self.assertRaises(ValueError):
            calc.compute_spec_gap(self_pass=1.1, omit_rate=0.2)
        with self.assertRaises(ValueError):
            calc.compute_spec_gap(self_pass=0.9, omit_rate=0.2, oversight_recall=-0.1)

    def test_cli_subcommands_and_book_examples(self) -> None:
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
        self.assertIn("113.16x", proc.stdout)
        self.assertIn("24.84%", proc.stdout)
        self.assertIn("A: 850/1000, B: 840/1000, disagreements: 10", proc.stdout.splitlines())
        self.assertIn("A: 850/1000, B: 840/1000, disagreements: 290", proc.stdout)
        self.assertIn("A: 6400, B: 6150, saving: 250", proc.stdout)
        self.assertIn("One quarter: -50, two quarters: 200", proc.stdout)
        self.assertIn("Break-even extra review hours: 24", proc.stdout)

        tb_proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "calculations" / "calc.py"),
                "trace-bloat",
                "--turns",
                "281",
                "--avg-turn-kb",
                "10",
                "--reuse-ratio",
                "0.882",
                "--pack-overhead",
                "0.10",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        tb_json = json.loads(tb_proc.stdout)
        self.assertAlmostEqual(tb_json["packed_compression_ratio"], 113.16, places=2)

        sg_proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "calculations" / "calc.py"),
                "spec-gap",
                "--self-pass",
                "1.0",
                "--omit-rate",
                "0.196",
                "--oversight-recall",
                "0.5",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        sg_json = json.loads(sg_proc.stdout)
        self.assertAlmostEqual(sg_json["true_ref_pass_pct"], 80.4, places=2)
        self.assertAlmostEqual(sg_json["residual_false_cert_pct"], 9.8, places=2)

    def test_chapters_present(self) -> None:
        expected = [
            ("00-preface.md", "# Preface: All Benchmarks Are Wrong, Some Are Useful"),
            ("01-measurement-stack.md", "# Chapter 1: Anatomy of an AI Benchmark (The Measurement Stack)"),
            ("02-validity-and-decisions.md", "# Chapter 2: Validity, Baselines, and Heavy-Tailed Decisions"),
            ("03-levels-of-benchmarks.md", "# Chapter 3: Benchmarks' First Exam — The 13 Levels (L0–L12)"),
            ("04-sample-size-and-power.md", "# Chapter 4: Sample Size, Psychometrics, and Statistical Power"),
            ("05-stochasticity-and-cost.md", "# Chapter 5: Stochasticity, pass@k vs. pass^k, and Cost-Latency Frontiers"),
            ("06-saturation-and-half-life.md", "# Chapter 6: Saturation, Headroom, and Benchmark Half-Life"),
            ("07-contamination-and-leakage.md", "# Chapter 7: Contamination, Memorization, and Benchmaxxing"),
            ("08-verifiers-and-judges.md", "# Chapter 8: Verifiers, Specification Authorship, and Judge Calibration"),
            ("09-agentic-harnesses.md", "# Chapter 9: Agentic Harnesses, Scaffolds, and Muddy Simulations"),
            ("10-authoring-and-economics.md", "# Chapter 10: Authoring Frontier Tasks & The Big Bench Economy"),
            ("11-production-flywheels.md", "# Chapter 11: Production Eval Flywheels, Trace Lakes, and Local Post-Training"),
            ("12-human-oversight-and-provenance.md", "# Chapter 12: Scalable Oversight, Provenance, and Human Understanding"),
            ("13-design-checklist.md", "# Chapter 13: Design Checklist, Living Governance, and References"),
            ("14-benchmarking-benchmarks.md", "# Chapter 14: Which Benchmarks Are Worth Running?"),
        ]
        chapters = sorted((ROOT / "chapters").glob("*.md"))
        self.assertEqual([p.name for p in chapters], [name for name, _ in expected])
        for path, title in zip(chapters, [t for _, t in expected]):
            lines = [
                ln.strip()
                for ln in path.read_text(encoding="utf-8").splitlines()
                if ln.strip().startswith("# ")
            ]
            self.assertTrue(lines, f"Missing H1 in {path.name}")
            self.assertEqual(lines[0], title)

    def test_public_facts_and_citation_guardrails(self) -> None:
        banned = (
            "0.78",
            "benchmarkfirstexam.com/assets/paper.pdf",
            "Benchmark's First Exam",
            "benchmark-first-exam-website",
            "benchmark-first-exam-paper",
            "benchmark-radar-paper",
            "benchmark-radar.org/blog/2026-",
            "benchmark-radar.org/blog/zh/2026-",
        )
        targets = (
            list((ROOT / "chapters").glob("*.md"))
            + list((ROOT / "book-zh").glob("*.md"))
            + [
                p
                for p in (
                    ROOT / "README.md",
                    ROOT / "README.zh-CN.md",
                    ROOT / "docs" / "zh-CN" / "README.md",
                    ROOT / "CITATION.cff",
                    ROOT / "CITATIONS.bib",
                )
                if p.exists()
            ]
        )
        for path in targets:
            content = path.read_text(encoding="utf-8")
            for term in banned:
                self.assertNotIn(term, content, f"Banned string {term!r} found in {path.name}")
        bib = (ROOT / "CITATIONS.bib").read_text(encoding="utf-8")
        self.assertIn("Khan, Faizan", bib)
        self.assertIn("wu2026benchmarkradarlivingdatabase", bib)
        self.assertIn("wu2026bfe", bib)


if __name__ == "__main__":
    unittest.main()
