import importlib.util
import json
import os
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_pdf  # noqa: E402
import check_i18n  # noqa: E402
import site_seo  # noqa: E402

HAS_DOCS_TOOLCHAIN = all(
    importlib.util.find_spec(mod) is not None
    for mod in ("yaml", "mkdocs", "weasyprint")
)

CANONICAL_SLUGS = [
    ("00-preface.md", "Preface: All Benchmarks Are Wrong, Some Are Useful", "序言：所有基准都是错的，但有些有用"),
    ("01-measurement-stack.md", "Chapter 1: Anatomy of an AI Benchmark", "第 1 章：AI Benchmark 的解剖结构（五层测量栈）"),
    ("02-validity-and-decisions.md", "Chapter 2: Validity, Baselines, and Heavy-Tailed Decisions", "第 2 章：效度、基线与重尾部署决策"),
    ("03-levels-of-benchmarks.md", "Chapter 3: Benchmarks' First Exam — The 13 Levels (L0–L12)", "第 3 章：Benchmarks' First Exam —— AI Benchmark 的 13 个等级（L0–L12）"),
    ("04-sample-size-and-power.md", "Chapter 4: Sample Size, Psychometrics, and Statistical Power", "第 4 章：样本量、心理测量学与统计检验力"),
    ("05-stochasticity-and-cost.md", "Chapter 5: Stochasticity, pass@k vs. pass^k, and Cost", "第 5 章：随机性、pass@k 与 pass^k，以及成本—延迟前沿"),
    ("06-saturation-and-half-life.md", "Chapter 6: Saturation, Headroom, and Benchmark Half-Life", "第 6 章：饱和、剩余空间与 Benchmark 半衰期"),
    ("07-contamination-and-leakage.md", "Chapter 7: Contamination, Memorization, and Benchmaxxing", "第 7 章：数据污染、题目记忆与 Benchmaxxing"),
    ("08-verifiers-and-judges.md", "Chapter 8: Verifiers, Specification Authorship, and Judge Calibration", "第 8 章：验证器、规约归属与裁判校准"),
    ("09-agentic-harnesses.md", "Chapter 9: Agentic Harnesses, Scaffolds, and Muddy Simulations", "第 9 章：Agent 外壳、脚手架敏感性与泥泞仿真"),
    ("10-authoring-and-economics.md", "Chapter 10: Authoring Frontier Tasks & The Big Bench Economy", "第 10 章：前沿任务构建与“大 Bench”经济学"),
    ("11-production-flywheels.md", "Chapter 11: Production Eval Flywheels, Trace Lakes, and Local Post-Training", "第 11 章：生产级评测飞轮、轨迹湖与私有后训练"),
    ("12-human-oversight-and-provenance.md", "Chapter 12: Scalable Oversight, Provenance, and Human Understanding", "第 12 章：可扩展监督、溯源审计与人类理解力"),
    ("13-design-checklist.md", "Chapter 13: Design Checklist, Living Governance, and References", "第 13 章：设计清单、动态治理与参考文献"),
    ("14-benchmarking-benchmarks.md", "Chapter 14: Which Benchmarks Are Worth Running?", "第 14 章：什么题值得刷？如何评测 Benchmark"),
]


class TestMultiLanguageInfra(unittest.TestCase):
    def setUp(self) -> None:
        # Never use /tmp or any directory named tmp/temp/temporary
        self.fixture_base = ROOT / "build" / f"unit-fixtures-{os.getpid()}"
        if self.fixture_base.exists():
            shutil.rmtree(self.fixture_base)
        self.fixture_base.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        if self.fixture_base.exists():
            shutil.rmtree(self.fixture_base)
        build_dir = ROOT / "build"
        if build_dir.exists() and not any(build_dir.iterdir()):
            build_dir.rmdir()

    def _create_min_repo(self, name: str, include_zh: bool = True) -> Path:
        repo = self.fixture_base / name
        (repo / "i18n").mkdir(parents=True)
        (repo / "chapters").mkdir(parents=True)
        (repo / "extras").mkdir(parents=True)
        shutil.copy2(ROOT / "i18n" / "languages.json", repo / "i18n" / "languages.json")
        shutil.copy2(ROOT / "mkdocs.yml", repo / "mkdocs.yml")
        shutil.copy2(ROOT / "extras" / "extra.css", repo / "extras" / "extra.css")
        shutil.copy2(ROOT / "extras" / "mathjax.js", repo / "extras" / "mathjax.js")

        (repo / "README.md").write_text(
            "# Understanding AI Benchmarks\n\n"
            "> [!TIP]\n"
            "> **Quick Links**\n"
            "> - Start with [Preface](chapters/00-preface.md)\n"
            "> - Download [AI-Benchmark-Book.pdf](AI-Benchmark-Book.pdf)\n\n"
            "Catalog includes **33,735** records and **74.0%** L0–L2 items.\n",
            encoding="utf-8",
        )

        if include_zh:
            (repo / "book-zh").mkdir(parents=True)
            (repo / "docs" / "zh-CN").mkdir(parents=True)
            (repo / "docs" / "zh-CN" / "README.md").write_text(
                "# 理解 AI Benchmark：定量分析、能力分级与评测设计\n\n"
                "> [!TIP]\n"
                "> **在线阅读与下载**\n"
                "> - 从 [序言](../../book-zh/00-preface.md) 开始阅读\n"
                "> - 下载 [AI-Benchmark-Book-zh-CN.pdf](../../AI-Benchmark-Book-zh-CN.pdf)\n\n"
                "乔治·博克斯名言：所有基准都是错的，但有些有用。共收录 **33,735** 条记录，其中 **74.0%** 位于第 1 档（L0–L2），并设有严格基线对照。\n",
                encoding="utf-8",
            )

        for slug, en_title, zh_title in CANONICAL_SLUGS:
            en_body = (
                "<!-- book-nav-start -->\n"
                "← [Home](../README.md) | Language: English · [简体中文](../book-zh/" + slug + ")\n"
                "<!-- book-nav-end -->\n"
                "---\n"
                f"# {en_title}\n\n"
                "Across **33,735** records (**4,631** levelled, **74.0%** L0–L2), cost ranges from $105–$234/task at $20B scale.\n\n"
                "## Section Heading\n\n"
                "Inline math $\\hat{p}_{\\text{true}} = \\frac{\\hat{p}_{\\text{obs}} + q_0 - 1}{q_1 + q_0 - 1}$ and $\\left\\lceil \\frac{n}{k} \\right\\rceil \\ge 2$.\n\n"
                "$$\\text{pass@}k = 1 - \\frac{\\binom{n-c}{k}}{\\binom{n}{k}}$$\n"
            )
            (repo / "chapters" / slug).write_text(en_body, encoding="utf-8")

            if include_zh:
                zh_body = (
                    "<!-- book-nav-start -->\n"
                    "← [返回目录](../docs/zh-CN/README.md) | 语言：[English](../chapters/" + slug + ") · 简体中文\n"
                    "<!-- book-nav-end -->\n"
                    f"# {zh_title}\n\n"
                    "在 **33,735** 条记录（**4,631** 条已定级，**74.0%** 位于第 1 档 L0–L2）中，AI benchmark 需要预注册基线，单任务成本约 $105–$234/task，估值达 $20B。\n\n"
                    "## 核心定量分析\n\n"
                    "行内公式 $\\hat{p}_{\\text{true}} = \\frac{\\hat{p}_{\\text{obs}} + q_0 - 1}{q_1 + q_0 - 1}$ 与 $(1 + p)\\sum_{t=1}^{T} \\Delta_t \\approx O(T)$。\n\n"
                    "$$\\text{SE}(\\hat{p}) = \\sqrt{\\frac{\\hat{p}(1-\\hat{p})}{n}}$$\n"
                )
                (repo / "book-zh" / slug).write_text(zh_body, encoding="utf-8")

        return repo

    def test_repo_i18n_check_passes(self) -> None:
        errors = check_i18n.run_i18n_checks(ROOT)
        self.assertEqual(errors, [])

    def test_recursive_latex_to_html_and_unrendered_assertion(self) -> None:
        expressions = [
            r"\text{SE}(\hat{p}) = \sqrt{\frac{\hat{p}(1-\hat{p})}{n}}",
            r"\text{pass@}k = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}",
            r"\left\lceil \frac{n \cdot \ln(1/\alpha)}{\Delta^2} \right\rceil \ge \sum_{t=1}^{T} \prod_{j=1}^{m} \mathbf{x}_{t,j}",
            r"\mathrm{Bias}(\bar{x}, \tilde{y}) \approx \pm \infty \implies A \iff B \to C \leftrightarrow D",
            r"\alpha + \beta + \gamma + \delta + \lambda + \mu + \rho + \sigma + \tau + \omega + \Lambda + \Sigma + \Omega \neq 100\%",
            r"p_{\text{ref}} = p_{\text{self}}(1 - \delta_{\text{omit}}) + p_{\text{omit}}\delta_{\text{omit}} \in [0, 1]",
        ]
        for expr in expressions:
            rendered = build_pdf.latex_to_html(expr, display=True)
            build_pdf.assert_no_unrendered_latex(rendered, context=expr)
            self.assertNotIn("\\", rendered)

        # Unknown LaTeX commands MUST be flagged by assert_no_unrendered_latex
        with self.assertRaises(ValueError):
            build_pdf.md_to_html("# Title\n\nBroken $\\totallyunknownmacro{x}$ here.\n")

    def test_strip_github_nav_and_localized_svgs(self) -> None:
        manifest = build_pdf.load_i18n_manifest()
        en_cfg = manifest["languages"]["en"]
        zh_cfg = manifest["languages"]["zh-CN"]

        sample = (
            "← [Index](../README.md) | Language: English | 简体中文\n"
            "---\n"
            "# Chapter 1: Test\n\n"
            "## Section One\n\n"
            "Body text.\n"
        )
        cleaned = build_pdf.strip_github_nav(sample)
        self.assertTrue(cleaned.startswith("# Chapter 1: Test"))
        self.assertNotIn("Language:", cleaned)

        for prefix in ("01", "02", "03", "10", "11"):
            fname = f"{prefix}-chapter.md"
            en_svg = build_pdf.render_chapter_svg(fname, en_cfg)
            zh_svg = build_pdf.render_chapter_svg(fname, zh_cfg, en_cfg)
            self.assertIsNotNone(en_svg)
            self.assertIsNotNone(zh_svg)
            self.assertIn("<svg ", en_svg)
            self.assertIn("<svg ", zh_svg)
            self.assertNotIn("基准", zh_svg)

        zh_bfe_svg = build_pdf.render_chapter_svg("03-levels-of-benchmarks.md", zh_cfg, en_cfg)
        assert zh_bfe_svg is not None
        self.assertIn("第 1 档：单一已知答案（L0–L2）", zh_bfe_svg)
        self.assertIn("L12 提出问题", zh_bfe_svg)

    def test_i18n_checker_catches_parity_links_math_and_zh_rules(self) -> None:
        repo = self._create_min_repo("valid-bilingual", include_zh=True)
        self.assertEqual(check_i18n.run_i18n_checks(repo), [])

        # 1. Forbidden "基准" outside George Box's phrase
        ch1_zh = repo / "book-zh" / "01-measurement-stack.md"
        orig_ch1 = ch1_zh.read_text(encoding="utf-8")
        ch1_zh.write_text(orig_ch1 + "\n这里错误地写了基准测试。\n", encoding="utf-8")
        errs = check_i18n.run_i18n_checks(repo)
        self.assertTrue(any("forbidden term '基准'" in e for e in errs), errs)

        # 2. Chinese chapter ordinal & stripped thousands comma
        ch1_zh.write_text(
            orig_ch1.replace("第 1 章", "第一章").replace("33,735", "33735"),
            encoding="utf-8",
        )
        errs = check_i18n.run_i18n_checks(repo)
        self.assertTrue(any("Arabic chapter numerals" in e for e in errs), errs)
        self.assertTrue(any("33,735" in e for e in errs), errs)
        ch1_zh.write_text(orig_ch1, encoding="utf-8")

        # 3. Unbalanced inline math delimiter
        ch2_en = repo / "chapters" / "02-validity-and-decisions.md"
        orig_ch2 = ch2_en.read_text(encoding="utf-8")
        ch2_en.write_text(orig_ch2 + "\nUnclosed formula $\\alpha + \\beta in text.\n", encoding="utf-8")
        errs = check_i18n.run_i18n_checks(repo)
        self.assertTrue(any("unbalanced inline '$'" in e for e in errs), errs)

        # 4. Broken relative link
        ch2_en.write_text(orig_ch2 + "\nBroken [ref](does-not-exist.md).\n", encoding="utf-8")
        errs = check_i18n.run_i18n_checks(repo)
        self.assertTrue(any("broken relative link" in e for e in errs), errs)
        ch2_en.write_text(orig_ch2, encoding="utf-8")

        # 5. Missing chapter filename parity
        (repo / "book-zh" / "13-design-checklist.md").unlink()
        errs = check_i18n.run_i18n_checks(repo)
        self.assertTrue(any("Missing 1 chapter file(s)" in e for e in errs), errs)

    def test_stdlib_site_seo_enrichment_scholar_hreflang_jsonld_and_manifests(self) -> None:
        """Pure-stdlib verification of Google Scholar tags, hreflang, JSON-LD, robots.txt, llms.txt, and sitemap.xml."""
        repo = self._create_min_repo("seo-stdlib", include_zh=True)
        site_dir = repo / "_site"
        for rel in (
            "index.html",
            "pdfs/index.html",
            "03-levels-of-benchmarks/index.html",
            "zh-CN/index.html",
            "zh-CN/pdfs/index.html",
            "zh-CN/03-levels-of-benchmarks/index.html",
        ):
            p = site_dir / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(
                "<!doctype html><html><head>"
                '<meta name="description" content="generic">'
                '<link rel="canonical" href="https://example.invalid/">'
                "</head><body><article><h1>Sample Heading</h1><p>Sample paragraph body text over fifty characters long for fallback.</p></article></body></html>",
                encoding="utf-8",
            )
        for pdf_name in ("AI-Benchmark-Book-arXiv.pdf", "AI-Benchmark-Book.pdf", "AI-Benchmark-Book-zh-CN.pdf"):
            (site_dir / pdf_name).write_bytes(b"%PDF-1.4\n")

        manifest = build_pdf.load_i18n_manifest(repo / "i18n" / "languages.json")
        active_langs = build_pdf.get_active_languages(repo, manifest)
        chapters_by_lang = {
            "en": [(slug, en_t) for slug, en_t, _ in CANONICAL_SLUGS],
            "zh-CN": [(slug, zh_t) for slug, _, zh_t in CANONICAL_SLUGS],
        }
        site_seo.enrich_built_site_seo(
            root=repo,
            site_dir=site_dir,
            manifest=manifest,
            active_langs=active_langs,
            chapters_by_lang=chapters_by_lang,
            staged_pdf_names={"AI-Benchmark-Book-arXiv.pdf", "AI-Benchmark-Book.pdf", "AI-Benchmark-Book-zh-CN.pdf"},
        )

        # 1. Root landing page carries exact arXiv Scholar tags, single canonical, hreflang, OG card, and Book JSON-LD
        en_home = (site_dir / "index.html").read_text(encoding="utf-8")
        self.assertEqual(en_home.count('rel="canonical"'), 1)
        self.assertEqual(en_home.count('name="description"'), 1)
        self.assertIn(f'content="{site_seo.SCHOLAR_EN_TITLE}"', en_home)
        self.assertIn('name="citation_author" content="Wu, Koutian"', en_home)
        self.assertIn('name="citation_pdf_url" content="https://ai-benchmark-book.com/AI-Benchmark-Book-arXiv.pdf"', en_home)
        self.assertIn('hreflang="zh-CN" href="https://ai-benchmark-book.com/zh-CN/"', en_home)
        self.assertIn('hreflang="x-default" href="https://ai-benchmark-book.com/"', en_home)
        self.assertIn('property="og:image" content="https://ai-benchmark-book.com/assets/og-card-en.png"', en_home)
        import re as _re
        m_ld = _re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', en_home, _re.DOTALL)
        self.assertIsNotNone(m_ld)
        ld_data = json.loads(m_ld.group(1))
        self.assertEqual(ld_data["@graph"][0]["@type"], ["Book", "ScholarlyArticle"])
        self.assertEqual(len(ld_data["@graph"][0]["hasPart"]), len(CANONICAL_SLUGS))

        # 2. Chinese landing page carries zh-CN Scholar tags and og-card-zh.png
        zh_home = (site_dir / "zh-CN" / "index.html").read_text(encoding="utf-8")
        self.assertIn(f'name="citation_title" content="{site_seo.SCHOLAR_ZH_TITLE}"', zh_home)
        self.assertIn('name="citation_pdf_url" content="https://ai-benchmark-book.com/AI-Benchmark-Book-zh-CN.pdf"', zh_home)
        self.assertIn('property="og:image" content="https://ai-benchmark-book.com/assets/og-card-zh.png"', zh_home)

        # 3. Individual chapter pages omit citation_pdf_url (avoiding Scholar fragmentation) and carry Chapter JSON-LD
        en_ch3 = (site_dir / "03-levels-of-benchmarks" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("citation_pdf_url", en_ch3)
        self.assertIn('href="https://ai-benchmark-book.com/03-levels-of-benchmarks/"', en_ch3)
        self.assertIn('hreflang="zh-CN" href="https://ai-benchmark-book.com/zh-CN/03-levels-of-benchmarks/"', en_ch3)
        self.assertIn('"BreadcrumbList"', en_ch3)

        # 4. OG card assets, robots.txt, llms.txt, and sitemap.xml exist and list hosted PDFs
        self.assertTrue((site_dir / "assets" / "og-card-en.png").is_file())
        self.assertTrue((site_dir / "assets" / "og-card-zh.png").is_file())
        robots = (site_dir / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Sitemap: https://ai-benchmark-book.com/sitemap.xml", robots)
        llms = (site_dir / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("https://ai-benchmark-book.com/AI-Benchmark-Book-arXiv.pdf", llms)
        self.assertIn("@misc{wu2026understandingaibenchmarks,", llms)
        sitemap = (site_dir / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("https://ai-benchmark-book.com/AI-Benchmark-Book-arXiv.pdf", sitemap)
        self.assertIn("https://ai-benchmark-book.com/llms.txt", sitemap)
        self.assertIn('hreflang="zh-CN"', sitemap)

    @unittest.skipUnless(HAS_DOCS_TOOLCHAIN, "Requires mkdocs, PyYAML, and weasyprint")
    def test_end_to_end_bilingual_zh_cn_pdf_and_mkdocs_site(self) -> None:
        import build_site

        repo = self._create_min_repo("e2e-bilingual", include_zh=True)
        scratch_env_dir = self.fixture_base / "runtime-work"
        scratch_env_dir.mkdir(parents=True, exist_ok=True)
        old_tmpdir = os.environ.get("TMPDIR")
        os.environ["TMPDIR"] = str(scratch_env_dir)
        try:
            # 1. Build both English and Simplified Chinese 15-chapter PDFs
            rc = build_pdf.main(["--lang", "all", "--root", str(repo)])
            self.assertEqual(rc, 0)
            en_pdf = repo / "AI-Benchmark-Book.pdf"
            zh_pdf = repo / "AI-Benchmark-Book-zh-CN.pdf"
            self.assertTrue(en_pdf.is_file())
            self.assertTrue(zh_pdf.is_file())
            self.assertGreater(zh_pdf.stat().st_size, 10_000)

            # Simulate companion arXiv PDF presence so all 3 download cards & tabs render
            (repo / "arxiv").mkdir(parents=True, exist_ok=True)
            shutil.copy2(en_pdf, repo / "arxiv" / "AI-Benchmark-Book-arXiv.pdf")

            # 2. Build bilingual MkDocs Material site (`/` + `/zh-CN/`) in `--strict` mode
            site_dir = build_site.stage_and_build_site(root=repo)
            self.assertTrue((site_dir / "index.html").is_file())
            self.assertTrue((site_dir / "zh-CN" / "index.html").is_file())
            self.assertTrue((site_dir / "pdfs" / "index.html").is_file())
            self.assertTrue((site_dir / "zh-CN" / "pdfs" / "index.html").is_file())
            self.assertTrue((site_dir / "AI-Benchmark-Book.pdf").is_file())
            self.assertTrue((site_dir / "AI-Benchmark-Book-zh-CN.pdf").is_file())
            self.assertTrue((site_dir / "AI-Benchmark-Book-arXiv.pdf").is_file())

            zh_ch3_html = (site_dir / "zh-CN" / "03-levels-of-benchmarks" / "index.html").read_text(encoding="utf-8")
            self.assertIn("第 1 档：单一已知答案（L0–L2）", zh_ch3_html)
            self.assertIn("简体中文", zh_ch3_html)

            zh_pdfs_html = (site_dir / "zh-CN" / "pdfs" / "index.html").read_text(encoding="utf-8")
            self.assertIn("AI-Benchmark-Book-arXiv.pdf", zh_pdfs_html)
            self.assertIn("AI-Benchmark-Book-zh-CN.pdf", zh_pdfs_html)
            self.assertIn("wu2026understandingaibenchmarks", zh_pdfs_html)
            self.assertTrue((site_dir / "robots.txt").is_file())
            self.assertTrue((site_dir / "llms.txt").is_file())
            self.assertTrue((site_dir / "sitemap.xml").is_file())
            self.assertTrue((site_dir / "assets" / "og-card-en.png").is_file())
            self.assertTrue((site_dir / "assets" / "og-card-zh.png").is_file())
        finally:
            if old_tmpdir is None:
                os.environ.pop("TMPDIR", None)
            else:
                os.environ["TMPDIR"] = old_tmpdir


if __name__ == "__main__":
    unittest.main()
