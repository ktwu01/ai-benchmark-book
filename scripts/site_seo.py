#!/usr/bin/env python3
"""Post-build SEO, Google Scholar, JSON-LD, hreflang, OG card, and AI-search generator.

Zero third-party Python package dependencies required (pure Python 3.10+ stdlib).

Enriches the built MkDocs `_site/` output with:
  1. Google Scholar Highwire Press `citation_*` tags on monograph landing and PDF
     edition pages (`/`, `/pdfs/`, `/zh-CN/`, `/zh-CN/pdfs/`) aligned byte-for-byte
     with `arxiv/main.tex` (`Understanding AI Benchmarks: Quantitative Analysis,
     Capability Taxonomy, and Evaluation Design`), while omitting `citation_pdf_url`
     on individual chapter pages so Google Scholar never splits the monograph into
     separate records for each chapter.
  2. Bidirectional `<link rel="canonical">` and `<link rel="alternate" hreflang=...>`
     (`en`, `zh-CN`, `x-default`) across every localized page and in `sitemap.xml`.
  3. Search-intent `<meta name="description">`, `<meta name="keywords">`, and
     `<meta name="author">` per chapter in English and Simplified Chinese.
  4. 1200x630 OpenGraph and X/Twitter `summary_large_image` social preview cards
     (`assets/og-card-en.png`, `assets/og-card-zh.png`).
  5. Schema.org JSON-LD (`@graph`: `Book` + `ScholarlyArticle` on landing/editions;
     `Chapter` + `TechArticle` + `BreadcrumbList` on chapters).
  6. `robots.txt`, deterministic `sitemap.xml` (including hosted PDFs and `llms.txt`),
     and `llms.txt` for AI answer engines (ChatGPT Search, Claude, Perplexity, Gemini).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import struct
import sys
import zlib
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent

SCHOLAR_EN_TITLE = (
    "Understanding AI Benchmarks: Quantitative Analysis, Capability Taxonomy, and Evaluation Design"
)
SCHOLAR_ZH_TITLE = "从零到一理解 AI Benchmark：定量分析、能力分级与评测设计"
AUTHOR_NAME = "Koutian Wu"
AUTHOR_CITATION = "Wu, Koutian"
AUTHOR_ORCID = "https://orcid.org/0000-0002-8409-3579"
AUTHOR_HOMEPAGE = "https://koutian.is-a.dev/"
AUTHOR_GITHUB = "https://github.com/ktwu01"
AUTHOR_EMAIL = "mailto:k@benchmark-radar.org"
PUBLICATION_DATE_SCHOLAR = "2026/12/20"
PUBLICATION_DATE_ISO = "2026-12-20"
BOOK_VERSION = "0.2.0"

RADAR_SITE_URL = "https://benchmark-radar.org/"
RADAR_ARXIV_URL = "https://arxiv.org/abs/2609.11115"
RADAR_DOI_URL = "https://doi.org/10.48550/arXiv.2609.11115"
BFE_SITE_URL = "https://benchmarkfirstexam.com/"
BFE_ARXIV_URL = "https://arxiv.org/abs/2612.02337"
BFE_DOI_URL = "https://doi.org/10.48550/arXiv.2612.02337"

# Curated search-intent descriptions and keywords for every chapter (en + zh-CN).
CHAPTER_SEO: dict[str, dict[str, dict[str, str]]] = {
    "en": {
        "index": {
            "description": (
                "Open-source 15-chapter quantitative monograph on AI benchmarks and LLM/agent evaluation: "
                "5-layer measurement stack, BFE 1.1 13 capability levels (L0–L12), McNemar statistical power, "
                "pass@k vs. pass^k, benchmark half-life (15.0 to 3.8 months), contamination, Rogan-Gladen "
                "LLM judge calibration, zero-trust harnesses, and Python calculators."
            ),
            "keywords": (
                "Understanding AI Benchmarks, AI benchmarks, LLM evaluation, agent evaluation, evaluation design, "
                "Benchmarks' First Exam, BFE 1.1, Benchmark Radar, pass@k vs pass^k, benchmark saturation, "
                "benchmark contamination, benchmaxxing, LLM as a judge calibration, Koutian Wu"
            ),
        },
        "pdfs": {
            "description": (
                "Download and cite Understanding AI Benchmarks (v0.2.0): English monograph PDF, Simplified Chinese "
                "monograph PDF, and arXiv two-column academic preprint PDF with BibTeX and APA citations."
            ),
            "keywords": (
                "Understanding AI Benchmarks PDF, AI benchmark book PDF, AI evaluation monograph preprint, "
                "from zero to one AI benchmark PDF, Koutian Wu BibTeX"
            ),
        },
        "00-preface": {
            "description": (
                "Preface: Adapting George Box's dictum ('all benchmarks are wrong, some are useful') to separate "
                "AI benchmark capability ceilings from construct validity across 38,904 discovery artifacts and 4,530 catalog benchmarks."
            ),
            "keywords": "all benchmarks are wrong some are useful, AI benchmark construct validity, capability ceiling, AI evaluation monograph",
        },
        "01-measurement-stack": {
            "description": (
                "Anatomy of an AI benchmark: formalizing every score as a 5-layer measurement stack "
                "y = f(Model, D, S, H, V, M, t), item-response matrices, and Benchmark Radar's silence rule."
            ),
            "keywords": "AI benchmark anatomy, 5-layer measurement stack, evaluation harness scaffold verifier, item response matrix, Benchmark Radar",
        },
        "02-validity-and-decisions": {
            "description": (
                "Construct validity, pre-registered baselines, and why a reliable R&D compass fails as a deployment "
                "certificate under heavy-tailed operational loss skewness."
            ),
            "keywords": "AI benchmark construct validity, compass vs certificate, heavy-tailed deployment risk, LLM evaluation baselines",
        },
        "03-levels-of-benchmarks": {
            "description": (
                "Benchmarks' First Exam (BFE 1.1): the 13 levels of AI benchmarks (L0 Retrieval to L12 Problem formulation). "
                "Why 81.1% of 4,525 census benchmarks and 55.2% of model-card mentions grade a single known answer, and only 1 of 4,525 reaches L9+."
            ),
            "keywords": "13 levels of AI benchmarks, Benchmarks' First Exam, BFE 1.1, AI benchmark taxonomy, known vs unknown answer benchmarks",
        },
        "04-sample-size-and-power": {
            "description": (
                "AI benchmark sample size, psychometrics, IRT, cluster-adjusted effective sample size, paired McNemar tests "
                "(2.7x sample reduction), and exact Clopper-Pearson zero-failure bounds (0/1000 <= 0.30%)."
            ),
            "keywords": "AI benchmark sample size calculator, paired McNemar test LLM evaluation, Clopper-Pearson zero failure bound, IRT psychometrics AI eval",
        },
        "05-stochasticity-and-cost": {
            "description": (
                "Stochasticity in LLM and agent evaluations: unbiased pass@k vs. autonomous pass^k reliability, "
                "multi-trial variance, $105–$234/task frontier budgets, and cost-accuracy-latency Pareto frontiers."
            ),
            "keywords": "pass@k vs pass^k, unbiased pass@k estimator, AI agent evaluation cost latency Pareto frontier, LLM evaluation variance",
        },
        "06-saturation-and-half-life": {
            "description": (
                "AI benchmark saturation, defect-adjusted ceilings C_eff = 1 - d, right-censored survival analysis showing "
                "median static benchmark half-life fell 75% (15.0 to 3.8 months), and protocol-locked reproducibility audits."
            ),
            "keywords": "AI benchmark saturation, benchmark half-life, leaderboard ceiling effect, benchmark item defect rate, evaluation headroom",
        },
        "07-contamination-and-leakage": {
            "description": (
                "Training-test contamination, memorization, and benchmaxxing: Putnam-AXIOM functional variants (36 pp drop), "
                "CoT test-recognition audits, canary strings, and rolling private evaluation splits."
            ),
            "keywords": "LLM benchmark contamination, benchmaxxing, test set leakage detection, Putnam-AXIOM memorization, private evaluation splits",
        },
        "08-verifiers-and-judges": {
            "description": (
                "Verifiers, specification authorship inflation (VeriBench Lean 4 omitted clauses on 19.6%–25.5% of tasks), "
                "ESM-Bench regex false passes, Rogan-Gladen LLM-as-a-judge bias correction, and CertJudge collapse."
            ),
            "keywords": "LLM as a judge calibration, Rogan-Gladen bias correction, VeriBench specification gaming, reward hacking verifiers, CertJudge",
        },
        "09-agentic-harnesses": {
            "description": (
                "Agentic evaluation harnesses, scaffold sensitivity (ASI-Bench 50.91 to 26.62 drop under guidance withdrawal), "
                "zero-trust containers preventing kernel/grader exploits, and muddy multi-actor simulations."
            ),
            "keywords": "AI agent evaluation harness, scaffold sensitivity, zero-trust sandbox evaluation, ASI-Bench, agentic benchmark design",
        },
        "10-authoring-and-economics": {
            "description": (
                "How to author frontier AI benchmark tasks (Find, Cut, Build, Run & Read trajectory audits) and navigate "
                "$1,000–$2,000/item Big Bench unit economics."
            ),
            "keywords": "how to build an AI benchmark, frontier task authoring, evaluation economics, trajectory audit, oracle verification",
        },
        "11-production-flywheels": {
            "description": (
                "Production eval flywheels and trace lakes: curing O(T^2) multi-turn tool-trace bloat via tree-aware prefix packing "
                "(113x–217x compression) and post-training compact 500M–4B domain models."
            ),
            "keywords": "production eval flywheel, agent trace lake, tree prefix packing O(T^2), post-training on production traces",
        },
        "12-human-oversight-and-provenance": {
            "description": (
                "Scalable oversight, AI code provenance (why Git Co-Authored-By trailers miss 97.4% of agent commits), "
                "and bounding silent false deployment certificates."
            ),
            "keywords": "scalable oversight evaluation, AI git provenance Co-Authored-By, human oversight AI agents, silent false certificates",
        },
        "14-benchmarking-benchmarks": {
            "description": "Audit a benchmark and estimate the value of its model recommendation on future work.",
            "keywords": "benchmark selection, meta-evaluation, decision regret",
        },
        "13-design-checklist": {
            "description": (
                "14-gate AI benchmark release checklist, IRT item-defect triage loops (84% bug-detection precision), "
                "living benchmark governance, and primary bibliography."
            ),
            "keywords": "AI benchmark design checklist, benchmark governance, IRT item bug triage, evaluation release checklist",
        },
    },
    "zh-CN": {
        "index": {
            "description": (
                "《从零到一理解 AI Benchmark：定量分析、能力分级与评测设计》开源 15 章专著：涵盖五层测量栈、"
                "BFE 1.1 的 13 个能力等级（L0–L12）、McNemar 统计检验力、pass@k 与 pass^k、评测集半衰期（15.0 降至 3.8 个月）、"
                "数据污染与 Benchmaxxing、Rogan-Gladen 裁判校准、零信任 Agent 外壳及零依赖 Python 计算器。"
            ),
            "keywords": (
                "从零到一理解 AI Benchmark, AI大模型评测, Agent评测, Benchmark设计, Benchmarks' First Exam, "
                "Benchmark Radar, pass@k与pass^k, 评测集半衰期, 数据污染, Benchmaxxing, LLM裁判校准, 吴口天"
            ),
        },
        "pdfs": {
            "description": (
                "在线阅读、下载与引用《从零到一理解 AI Benchmark》（v0.2.0）：提供简体中文排版专著 PDF、"
                "英文排版专著 PDF、arXiv 双栏学术预印本 PDF 以及 BibTeX 与 APA 标准引用格式。"
            ),
            "keywords": "从零到一理解 AI Benchmark PDF下载, AI大模型评测专著PDF, AI Benchmark电子书, BibTeX引用",
        },
        "00-preface": {
            "description": "序言：借乔治·博克斯名言“所有基准都是错的，但有些有用”，在 38,904 条发现记录与 4,530 个目录评测集中拆解能力上限与构念效度。",
            "keywords": "所有基准都是错的但有些有用, AI评测构念效度, 能力上限, 大模型评测专著",
        },
        "01-measurement-stack": {
            "description": "第 1 章：将每个评测分数形式化为五层测量栈 y = f(Model, D, S, H, V, M, t)，详解题目响应矩阵与 Benchmark Radar 沉默规则。",
            "keywords": "AI Benchmark五层测量栈, 评测脚手架与外壳, 题目响应矩阵, Benchmark Radar沉默规则",
        },
        "02-validity-and-decisions": {
            "description": "第 2 章：构念效度、预注册基线，以及为何在重尾损失偏度下可靠的研发“指南针”不能直接充当上线“证书”。",
            "keywords": "AI评测构念效度, 指南针与证书, 重尾部署风险, 预注册基线",
        },
        "03-levels-of-benchmarks": {
            "description": "第 3 章：Benchmarks' First Exam（BFE 1.1）的 13 个等级（L0 检索至 L12 提出问题）——为何 81.1% 的普查评测集与 55.2% 的模型卡提及仍停留在单一已知答案（L0–L2）。",
            "keywords": "AI Benchmark 13个等级, Benchmarks' First Exam, BFE 1.1, 大模型评测分级, 未知答案评测",
        },
        "04-sample-size-and-power": {
            "description": "第 4 章：AI 评测样本量计算、心理测量学 IRT、成对 McNemar 检验（降低 2.7 倍样本需求）与 Clopper-Pearson 零失败精确置信上界。",
            "keywords": "大模型评测样本量计算, 成对McNemar检验, Clopper-Pearson零失败上界, 心理测量学IRT",
        },
        "05-stochasticity-and-cost": {
            "description": "第 5 章：评测随机性、无偏 pass@k 与自主可靠性 pass^k 的分野、单任务 105–234 美元前沿预算及成本—准确率—延迟帕累托前沿。",
            "keywords": "pass@k与pass^k区别, 无偏pass@k估计, Agent评测成本延迟前沿, 大模型评测方差",
        },
        "06-saturation-and-half-life": {
            "description": "第 6 章：评测集饱和、缺陷修正上限 C_eff = 1 - d、静态评测集中位半衰期缩水 75%（15.0 降至 3.8 个月）的生存分析与固定协议复现审计。",
            "keywords": "AI评测集饱和, Benchmark半衰期, 排行榜天花板效应, 错题率上限修正",
        },
        "07-contamination-and-leakage": {
            "description": "第 7 章：训练数据污染、题目记忆与 Benchmaxxing——Putnam-AXIOM 函数变体（暴跌 36 个百分点）、思维链认题审计与滚动私有集设计。",
            "keywords": "大模型数据污染检测, Benchmaxxing刷榜, 题库泄露, Putnam-AXIOM记忆效应, 滚动私有评测集",
        },
        "08-verifiers-and-judges": {
            "description": "第 8 章：验证器漏洞、VeriBench 自我编写 Lean 4 规约遗漏（19.6%–25.5%）、ESM-Bench 正则误判、Rogan-Gladen LLM 裁判偏差校准与 CertJudge 失效。",
            "keywords": "LLM-as-a-Judge校准, Rogan-Gladen偏差修正, VeriBench规约作弊, 验证器奖励黑客, CertJudge",
        },
        "09-agentic-harnesses": {
            "description": "第 9 章：Agent 评测外壳、脚手架撤除敏感性（ASI-Bench 从 50.91 跌至 26.62）、防内核利用的零信任容器隔离与多智能体泥泞仿真。",
            "keywords": "Agent评测沙箱与外壳, 脚手架敏感性, 零信任容器评测, ASI-Bench, 多智能体仿真评测",
        },
        "10-authoring-and-economics": {
            "description": "第 10 章：前沿评测任务构建四步闭环（发现、切片、构建、运行与精读轨迹）与单题 1,000–2,000 美元的“大 Bench”经济学。",
            "keywords": "如何构建AI评测集, 前沿评测出题方法, 评测轨迹精读审计, 大Bench经济学",
        },
        "11-production-flywheels": {
            "description": "第 11 章：生产级评测飞轮与轨迹湖——用树状前缀打包消除多轮工具调用 O(T^2) 膨胀（113×–217× 压缩）并微调 500M–4B 私有小模型。",
            "keywords": "生产级评测飞轮, Agent轨迹湖, 树状前缀打包压缩, 线上流量转回归评测",
        },
        "12-human-oversight-and-provenance": {
            "description": "第 12 章：可扩展人类监督、AI 代码溯源审计（为何 Git Co-Authored-By 漏掉 97.4% 的智能体提交）与静默虚假证书风险上界。",
            "keywords": "可扩展监督评测, AI代码Git溯源审计, 人类理解力与监督, 静默虚假部署证书",
        },
        "14-benchmarking-benchmarks": {
            "description": "用十二项审计和编程助手采购算例检验一套评测能否改善模型选择。",
            "keywords": "元评测, 模型选型, 决策损失",
        },
        "13-design-checklist": {
            "description": "第 13 章：AI Benchmark v1.0 发布前 14 项门禁清单、IRT 错题分诊闭环（84% 缺陷定位准确率）、动态治理机制与核心参考文献。",
            "keywords": "AI评测集设计清单, Benchmark动态治理, IRT错题分诊, 评测发布门禁",
        },
    },
}


def CitationBlockBibtex() -> str:
    return (
        "@misc{wu2026understandingaibenchmarks,\n"
        f"  title        = {{{SCHOLAR_EN_TITLE}}},\n"
        f"  author       = {{{AUTHOR_CITATION}}},\n"
        "  year         = {2026},\n"
        "  month        = dec,\n"
        f"  note         = {{Open-source monograph v{BOOK_VERSION}; companion calculators and editions at https://ai-benchmark-book.com}},\n"
        "  url          = {https://ai-benchmark-book.com/},\n"
        "  pdf          = {https://ai-benchmark-book.com/AI-Benchmark-Book-arXiv.pdf}\n"
        "}"
    )


def CitationBlockApa() -> str:
    return (
        f"Wu, K. (2026). {SCHOLAR_EN_TITLE} (Version {BOOK_VERSION}). "
        "Benchmark Radar. https://ai-benchmark-book.com/"
    )


def build_editions_citation_markdown(lang_code: str) -> str:
    """Return localized Markdown citation section appended to `pdfs.md`."""
    bibtex = CitationBlockBibtex()
    apa = CitationBlockApa()
    if lang_code == "zh-CN":
        return (
            "\n## 引用方式（BibTeX 与 APA）\n\n"
            "如果本专著、13 级能力分类框架或 `calculations/calc.py` 计算工具对您的论文、技术报告或评测体系建设有帮助，"
            "请引用本专著，并按需同时引用配套数据源 **[Benchmark Radar](https://benchmark-radar.org/)**（`arXiv:2609.11115`）"
            "与 **[Benchmarks' First Exam (BFE 1.1)](https://benchmarkfirstexam.com/)**（`arXiv:2612.02337`）：\n\n"
            "**APA 格式**\n\n"
            f"```text\n{apa}\n```\n\n"
            "**BibTeX**\n\n"
            f"```bibtex\n{bibtex}\n```\n"
        )
    return (
        "\n## How to Cite (BibTeX & APA)\n\n"
        "If this monograph or its companion calculators (`calculations/calc.py`) support your research, technical report, "
        "or evaluation harness, please cite *Understanding AI Benchmarks* alongside "
        "**[Benchmark Radar](https://benchmark-radar.org/)** (`arXiv:2609.11115`) and "
        "**[Benchmarks' First Exam (BFE 1.1)](https://benchmarkfirstexam.com/)** (`arXiv:2612.02337`):\n\n"
        "**APA**\n\n"
        f"```text\n{apa}\n```\n\n"
        "**BibTeX**\n\n"
        f"```bibtex\n{bibtex}\n```\n"
    )


def _write_minimal_png(path: Path, width: int = 1200, height: int = 630, rgb: tuple[int, int, int] = (15, 23, 42)) -> None:
    """Pure-stdlib valid PNG writer used only when pre-rendered OG assets are absent (e.g. unit-test fixtures)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    row = b"\x00" + bytes(rgb) * width
    raw = row * height

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, level=6))
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png_bytes)


def stage_og_cards(root: Path, site_dir: Path) -> dict[str, str]:
    """Copy pre-rendered 1200x630 OG cards from `docs/assets/` into `_site/assets/` (with stdlib PNG fallback)."""
    assets_out = site_dir / "assets"
    assets_out.mkdir(parents=True, exist_ok=True)
    mapping = {
        "en": "og-card-en.png",
        "zh-CN": "og-card-zh.png",
    }
    for lang_code, fname in mapping.items():
        src = root / "docs" / "assets" / fname
        dst = assets_out / fname
        if src.is_file():
            shutil.copy2(src, dst)
        elif not dst.is_file():
            _write_minimal_png(dst)
    return {code: f"assets/{fname}" for code, fname in mapping.items()}


def _extract_h1_from_html(html_text: str, fallback: str) -> str:
    m = re.search(r"<h1[^>]*>(.*?)</h1>", html_text, flags=re.IGNORECASE | re.DOTALL)
    if not m:
        return fallback
    raw = re.sub(r"<a[^>]*class=\"headerlink\"[^>]*>.*?</a>", "", m.group(1), flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"<[^>]+>", "", raw)
    return html.unescape(text).strip() or fallback


def _extract_fallback_description(html_text: str, default_desc: str) -> str:
    article = re.search(r"<article[^>]*>(.*?)</article>", html_text, flags=re.IGNORECASE | re.DOTALL)
    scope = article.group(1) if article else html_text
    for pm in re.finditer(r"<p[^>]*>(.*?)</p>", scope, flags=re.IGNORECASE | re.DOTALL):
        txt = html.unescape(re.sub(r"<[^>]+>", "", pm.group(1))).strip()
        txt = re.sub(r"\s+", " ", txt)
        if len(txt) >= 50:
            return txt[:260].rstrip() + ("…" if len(txt) > 260 else "")
    return default_desc


def _page_url(site_url: str, lang_code: str, default_code: str, slug: str) -> str:
    base = site_url.rstrip("/")
    prefix = "" if lang_code == default_code else f"/{lang_code}"
    if slug == "index":
        return f"{base}{prefix}/"
    return f"{base}{prefix}/{slug}/"


def _author_jsonld() -> dict[str, Any]:
    return {
        "@type": "Person",
        "@id": f"{AUTHOR_HOMEPAGE}#person",
        "name": AUTHOR_NAME,
        "email": AUTHOR_EMAIL,
        "url": AUTHOR_HOMEPAGE,
        "affiliation": [
            {"@type": "CollegeOrUniversity", "name": "The University of Texas at Austin"},
            {"@type": "Organization", "name": "Benchmark Radar", "url": RADAR_SITE_URL},
        ],
        "sameAs": [
            AUTHOR_ORCID,
            AUTHOR_GITHUB,
            AUTHOR_HOMEPAGE,
        ],
    }


def _companion_citations_jsonld() -> list[dict[str, Any]]:
    return [
        {
            "@type": "ScholarlyArticle",
            "name": "Benchmark Radar: A Living Database and Search Engine for AI Benchmarks and Evaluation",
            "identifier": RADAR_DOI_URL,
            "url": RADAR_ARXIV_URL,
            "sameAs": [RADAR_SITE_URL, RADAR_DOI_URL],
        },
        {
            "@type": "ScholarlyArticle",
            "name": "Benchmarks' First Exam: 13 Levels of AI Benchmarks",
            "alternateName": "BFE 1.1",
            "identifier": BFE_DOI_URL,
            "url": BFE_ARXIV_URL,
            "sameAs": [BFE_SITE_URL, BFE_DOI_URL],
        },
    ]


def _build_page_jsonld(
    *,
    site_url: str,
    repo_url: str,
    lang_code: str,
    default_code: str,
    slug: str,
    page_title: str,
    description: str,
    canonical_url: str,
    chapter_catalogue: list[tuple[str, str]],
    staged_pdfs: list[str],
    chapter_position: int | None,
) -> dict[str, Any]:
    base = site_url.rstrip("/")
    book_id = f"{base}/#book" if lang_code == default_code else f"{base}/{lang_code}/#book"
    in_lang = "zh-CN" if lang_code == "zh-CN" else lang_code
    book_name = SCHOLAR_ZH_TITLE if lang_code == "zh-CN" else SCHOLAR_EN_TITLE

    if slug in ("index", "pdfs"):
        encodings = [
            {
                "@type": "MediaObject",
                "name": pdf_name,
                "contentUrl": f"{base}/{pdf_name}",
                "encodingFormat": "application/pdf",
            }
            for pdf_name in staged_pdfs
        ]
        parts = [
            {
                "@type": "Chapter",
                "position": idx,
                "name": ch_title,
                "url": _page_url(site_url, lang_code, default_code, ch_slug),
            }
            for idx, (ch_slug, ch_title) in enumerate(chapter_catalogue, start=1)
        ]
        book_node: dict[str, Any] = {
            "@type": ["Book", "ScholarlyArticle"],
            "@id": book_id,
            "name": book_name,
            "headline": book_name,
            "version": BOOK_VERSION,
            "inLanguage": in_lang,
            "url": _page_url(site_url, lang_code, default_code, "index"),
            "description": description,
            "author": _author_jsonld(),
            "publisher": {"@type": "Organization", "name": "Benchmark Radar", "url": RADAR_SITE_URL},
            "datePublished": PUBLICATION_DATE_ISO,
            "dateModified": PUBLICATION_DATE_ISO,
            "license": "https://www.apache.org/licenses/LICENSE-2.0",
            "isAccessibleForFree": True,
            "bookFormat": "https://schema.org/EBook",
            "numberOfPages": 68,
            "sameAs": [
                repo_url,
                f"{base}/",
            ],
            "isBasedOn": [RADAR_SITE_URL, BFE_SITE_URL],
            "citation": _companion_citations_jsonld(),
            "hasPart": parts,
        }
        if encodings:
            book_node["encoding"] = encodings
        return {
            "@context": "https://schema.org",
            "@graph": [book_node],
        }

    home_label = "全书概览" if lang_code == "zh-CN" else "Overview"
    home_url = _page_url(site_url, lang_code, default_code, "index")
    chapter_node: dict[str, Any] = {
        "@type": ["Chapter", "TechArticle"],
        "@id": f"{canonical_url}#chapter",
        "headline": page_title,
        "name": page_title,
        "description": description,
        "inLanguage": in_lang,
        "url": canonical_url,
        "author": _author_jsonld(),
        "datePublished": PUBLICATION_DATE_ISO,
        "dateModified": PUBLICATION_DATE_ISO,
        "isAccessibleForFree": True,
        "isPartOf": {
            "@type": "Book",
            "@id": book_id,
            "name": book_name,
            "url": home_url,
        },
    }
    if chapter_position is not None:
        chapter_node["position"] = chapter_position

    breadcrumb_node = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": home_label,
                "item": home_url,
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": page_title,
                "item": canonical_url,
            },
        ],
    }
    return {
        "@context": "https://schema.org",
        "@graph": [chapter_node, breadcrumb_node],
    }


def _strip_existing_conflicting_head_tags(html_text: str) -> str:
    """Remove generic MkDocs description/canonical/SEO block so re-runs stay idempotent and duplicate-free."""
    html_text = re.sub(
        r"\s*<!--\s*ai-benchmark-book-seo:start\s*-->.*?<!--\s*ai-benchmark-book-seo:end\s*-->",
        "",
        html_text,
        flags=re.DOTALL,
    )
    html_text = re.sub(
        r'\s*<meta\s+name="description"\s+content="[^"]*"\s*/?>',
        "",
        html_text,
        flags=re.IGNORECASE,
    )
    html_text = re.sub(
        r'\s*<meta\s+name="author"\s+content="[^"]*"\s*/?>',
        "",
        html_text,
        flags=re.IGNORECASE,
    )
    html_text = re.sub(
        r'\s*<link\s+rel="canonical"\s+href="[^"]*"\s*/?>',
        "",
        html_text,
        flags=re.IGNORECASE,
    )
    return html_text


def write_robots_txt(site_dir: Path, site_url: str) -> Path:
    base = site_url.rstrip("/")
    robots_path = site_dir / "robots.txt"
    robots_path.write_text(
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {base}/sitemap.xml\n",
        encoding="utf-8",
    )
    return robots_path


def write_llms_txt(
    *,
    site_dir: Path,
    site_url: str,
    repo_url: str,
    default_code: str,
    active_codes: list[str],
    chapters_by_lang: dict[str, list[tuple[str, str]]],
    staged_pdfs: list[str],
) -> Path:
    base = site_url.rstrip("/")
    lines: list[str] = [
        f"# {SCHOLAR_EN_TITLE}",
        "",
        f"> Open-source 15-chapter quantitative monograph (v{BOOK_VERSION}, {PUBLICATION_DATE_ISO}) by {AUTHOR_NAME} "
        "(UT Austin; Benchmark Radar, `k@benchmark-radar.org`, ORCID `0000-0002-8409-3579`), deriving AI benchmark "
        "validity, capability ceilings (L0–L12), statistical power, saturation survival half-lives, contamination audits, "
        "verifier/judge calibration, zero-trust agentic harnesses, and production trace flywheels from probability, "
        "psychometrics, and empirical data across Benchmark Radar (`arXiv:2609.11115`) and Benchmarks' First Exam (`arXiv:2612.02337`).",
        "",
        "## Canonical Links & Editions",
        "",
        f"- Web Monograph (English): {base}/",
    ]
    if "zh-CN" in active_codes:
        lines.append(f"- Web Monograph (Simplified Chinese / 简体中文在线阅读): {base}/zh-CN/")
    lines.append(f"- PDF & arXiv Editions Reader: {base}/pdfs/")
    for pdf_name in staged_pdfs:
        lines.append(f"- Direct PDF ({pdf_name}): {base}/{pdf_name}")
    lines.extend(
        [
            f"- Source Repository & Zero-Dependency Calculators (`calculations/calc.py`): {repo_url}",
            f"- Companion Database — Benchmark Radar (`arXiv:2609.11115`): {RADAR_SITE_URL}",
            f"- Companion Taxonomy — Benchmarks' First Exam (BFE 1.1, `arXiv:2612.02337`): {BFE_SITE_URL}",
            "",
            "## Key Empirical Findings & Quantitative Results",
            "",
            "- **Five-Layer Measurement Stack**: Every benchmark score is an observation $y = f(\\text{Model}, D, S, H, V, M, t)$ over task distribution, scaffold, harness, verifier, and metric; cross-protocol scores cannot be merged without protocol tags.",
            "- **13 Levels of AI Benchmarks (BFE 1.1, L0–L12)**: Across 33,735 Benchmark Radar v0.16.0 records (4,525 deduplicated levelled benchmarks) and 121 frontier model cards (v0.18.0; 1,613 levelled mentions), 81.1% of census benchmarks and 55.2% of model-card mentions test a single known answer (L0–L2), while only 1 of 4,525 census benchmarks (0.02%) and 0.2% of model-card mentions test answers unknown at run start (L9–L12).",
            "- **Statistical Power & Sample Size**: Paired McNemar item-level comparisons cut required sample size ~2.7x–2.8x relative to unpaired proportions; observing 0 failures in 1,000 trials bounds true failure rate only to <= 0.30% (95% Clopper-Pearson).",
            "- **Stochasticity (`pass@k` vs. `pass^k`)**: `pass@k` measures search/discovery potential whereas `pass^k = p^k` governs autonomous deployment reliability.",
            "- **Saturation & Benchmark Half-Life**: Right-censored survival analysis across 86 static benchmarks shows median time-to-saturation collapsed 75% from 15.0 to 3.8 months, while 0 of 8 headline near-ceiling scores repeated under fixed zero-assistance protocols.",
            "- **Contamination & Specification Gaming**: Functional variants on Putnam-AXIOM expose 36 percentage-point memorization drops; agents writing their own Lean 4 specifications on VeriBench omit required clauses on 19.6%–25.5% of tasks while proving 100% of their own theorems; uncalibrated LLM judges inflate weak models by +21.9 percentage points (correctable via Rogan-Gladen calibration on an anchor slice).",
            "- **Scaffold Sensitivity & Trace Flywheels**: Withdrawing prompt/tool scaffolding on ASI-Bench drops frontier performance from 50.91 to 26.62; tree-aware prefix packing eliminates $O(T^2)$ multi-turn tool-trace bloat with ~113x–217x token compression.",
            "",
            "## English Chapters",
            "",
        ]
    )

    en_chapters = chapters_by_lang.get(default_code, [])
    en_seo = CHAPTER_SEO.get("en", {})
    for ch_slug, ch_title in en_chapters:
        ch_url = _page_url(site_url, default_code, default_code, ch_slug)
        ch_desc = en_seo.get(ch_slug, {}).get("description", "")
        suffix = f" — {ch_desc}" if ch_desc else ""
        lines.append(f"- [{ch_title}]({ch_url}){suffix}")

    if "zh-CN" in active_codes and chapters_by_lang.get("zh-CN"):
        lines.extend(["", "## 简体中文版章节 (Simplified Chinese Chapters)", ""])
        zh_seo = CHAPTER_SEO.get("zh-CN", {})
        for ch_slug, ch_title in chapters_by_lang["zh-CN"]:
            ch_url = _page_url(site_url, "zh-CN", default_code, ch_slug)
            ch_desc = zh_seo.get(ch_slug, {}).get("description", "")
            suffix = f" —— {ch_desc}" if ch_desc else ""
            lines.append(f"- [{ch_title}]({ch_url}){suffix}")

    lines.extend(
        [
            "",
            "## Citation (BibTeX)",
            "",
            "```bibtex",
            CitationBlockBibtex(),
            "```",
            "",
        ]
    )

    llms_path = site_dir / "llms.txt"
    llms_path.write_text("\n".join(lines), encoding="utf-8")
    return llms_path


def write_sitemap_xml(
    *,
    site_dir: Path,
    site_url: str,
    default_code: str,
    active_codes: list[str],
    slugs_by_lang: dict[str, list[str]],
    staged_pdfs: list[str],
) -> Path:
    """Write deterministic `sitemap.xml` with `xhtml:link` hreflang alternates, PDFs, and `llms.txt`."""
    sm_ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    xhtml_ns = "http://www.w3.org/1999/xhtml"
    ET.register_namespace("", sm_ns)
    ET.register_namespace("xhtml", xhtml_ns)

    root_el = ET.Element(f"{{{sm_ns}}}urlset")
    base = site_url.rstrip("/")

    # Collect every HTML page and its available language alternates
    all_slugs_ordered: list[str] = []
    seen_slugs: set[str] = set()
    for code in active_codes:
        for slug in slugs_by_lang.get(code, []):
            if slug not in seen_slugs:
                seen_slugs.add(slug)
                all_slugs_ordered.append(slug)

    for lang_code in active_codes:
        for slug in slugs_by_lang.get(lang_code, []):
            loc = _page_url(site_url, lang_code, default_code, slug)
            url_el = ET.SubElement(root_el, f"{{{sm_ns}}}url")
            ET.SubElement(url_el, f"{{{sm_ns}}}loc").text = loc
            ET.SubElement(url_el, f"{{{sm_ns}}}lastmod").text = PUBLICATION_DATE_ISO

            # Emit bidirectional hreflang links across every locale carrying this slug
            available_for_slug = [c for c in active_codes if slug in slugs_by_lang.get(c, [])]
            if len(available_for_slug) >= 2:
                for alt_code in available_for_slug:
                    alt_href = _page_url(site_url, alt_code, default_code, slug)
                    ET.SubElement(
                        url_el,
                        f"{{{xhtml_ns}}}link",
                        {
                            "rel": "alternate",
                            "hreflang": alt_code,
                            "href": alt_href,
                        },
                    )
                if default_code in available_for_slug:
                    ET.SubElement(
                        url_el,
                        f"{{{xhtml_ns}}}link",
                        {
                            "rel": "alternate",
                            "hreflang": "x-default",
                            "href": _page_url(site_url, default_code, default_code, slug),
                        },
                    )

    # Append direct PDF assets (crucial for Google & Googlebot-Scholar discovery) and llms.txt
    for pdf_name in staged_pdfs:
        url_el = ET.SubElement(root_el, f"{{{sm_ns}}}url")
        ET.SubElement(url_el, f"{{{sm_ns}}}loc").text = f"{base}/{pdf_name}"
        ET.SubElement(url_el, f"{{{sm_ns}}}lastmod").text = PUBLICATION_DATE_ISO

    if (site_dir / "llms.txt").is_file():
        url_el = ET.SubElement(root_el, f"{{{sm_ns}}}url")
        ET.SubElement(url_el, f"{{{sm_ns}}}loc").text = f"{base}/llms.txt"
        ET.SubElement(url_el, f"{{{sm_ns}}}lastmod").text = PUBLICATION_DATE_ISO

    tree = ET.ElementTree(root_el)
    ET.indent(tree, space="  ")
    sitemap_path = site_dir / "sitemap.xml"
    tree.write(sitemap_path, encoding="utf-8", xml_declaration=True)
    # Remove unused gzipped MkDocs sitemap if present so it never drifts from sitemap.xml
    gz_sitemap = site_dir / "sitemap.xml.gz"
    if gz_sitemap.is_file():
        gz_sitemap.unlink()
    return sitemap_path


def enrich_built_site_seo(
    *,
    root: Path,
    site_dir: Path,
    manifest: dict[str, Any],
    active_langs: list[tuple[str, dict[str, Any]]],
    chapters_by_lang: dict[str, list[tuple[str, str]]],
    staged_pdf_names: set[str],
) -> None:
    """Inject full academic & search SEO metadata across `_site/` and write `robots.txt`, `llms.txt`, `sitemap.xml`."""
    site_url = str(manifest.get("site_url", "https://ai-benchmark-book.com/")).rstrip("/") + "/"
    base = site_url.rstrip("/")
    repo_url = str(manifest.get("repo_url", "https://github.com/ktwu01/ai-benchmark-book"))
    default_code = str(manifest.get("default_language", "en"))
    active_codes = [code for code, _ in active_langs]

    og_rel_by_lang = stage_og_cards(root, site_dir)

    arxiv_pdf_name = str(manifest.get("arxiv_public_pdf", "AI-Benchmark-Book-arXiv.pdf"))
    ordered_pdfs = [
        name
        for name in (arxiv_pdf_name, "AI-Benchmark-Book.pdf", "AI-Benchmark-Book-zh-CN.pdf")
        if name in staged_pdf_names and (site_dir / name).is_file()
    ]
    for extra_pdf in sorted(staged_pdf_names):
        if extra_pdf not in ordered_pdfs and (site_dir / extra_pdf).is_file():
            ordered_pdfs.append(extra_pdf)

    slugs_by_lang: dict[str, list[str]] = {}
    for lang_code, _cfg in active_langs:
        ch_slugs = [Path(fname).stem for fname, _ in chapters_by_lang.get(lang_code, [])]
        slugs_by_lang[lang_code] = ["index", *ch_slugs, "pdfs"]

    for lang_code, lang_cfg in active_langs:
        locale_root = site_dir if lang_code == default_code else (site_dir / lang_code)
        site_name = lang_cfg["web"]["site_name"]
        default_site_desc = lang_cfg["web"]["site_description"]
        seo_table = CHAPTER_SEO.get(lang_code, {})
        og_rel = og_rel_by_lang.get(lang_code, og_rel_by_lang["en"])
        og_image_url = f"{base}/{og_rel}"
        og_locale = "zh_CN" if lang_code == "zh-CN" else "en_US"
        alt_og_locales = ["en_US" if c != "zh-CN" else "zh_CN" for c in active_codes if c != lang_code]

        ch_list_stems = [(Path(fname).stem, title) for fname, title in chapters_by_lang.get(lang_code, [])]
        ch_pos_map = {stem: idx for idx, (stem, _) in enumerate(ch_list_stems, start=1)}

        for slug in slugs_by_lang[lang_code]:
            html_path = (locale_root / "index.html") if slug == "index" else (locale_root / slug / "index.html")
            if not html_path.is_file():
                continue

            raw_html = html_path.read_text(encoding="utf-8")
            cleaned_html = _strip_existing_conflicting_head_tags(raw_html)

            h1_title = _extract_h1_from_html(cleaned_html, site_name)
            curated = seo_table.get(slug, {})
            description = curated.get("description") or _extract_fallback_description(cleaned_html, default_site_desc)
            keywords = curated.get("keywords") or seo_table.get("index", {}).get("keywords", "AI benchmarks, evaluation design")
            canonical_url = _page_url(site_url, lang_code, default_code, slug)

            if slug == "index":
                og_title = SCHOLAR_ZH_TITLE if lang_code == "zh-CN" else SCHOLAR_EN_TITLE
                og_type = "book"
            elif slug == "pdfs":
                og_title = f"{h1_title} | {site_name}"
                og_type = "book"
            else:
                og_title = f"{h1_title} | {site_name}"
                og_type = "article"

            meta_lines: list[str] = [
                "  <!-- ai-benchmark-book-seo:start -->",
                f'  <meta name="description" content="{html.escape(description, quote=True)}" />',
                f'  <meta name="keywords" content="{html.escape(keywords, quote=True)}" />',
                f'  <meta name="author" content="{html.escape(AUTHOR_NAME, quote=True)}" />',
                f'  <link rel="canonical" href="{html.escape(canonical_url, quote=True)}" />',
            ]

            # Bidirectional hreflang cluster
            available_for_slug = [c for c in active_codes if slug in slugs_by_lang.get(c, [])]
            for alt_code in available_for_slug:
                alt_url = _page_url(site_url, alt_code, default_code, slug)
                meta_lines.append(
                    f'  <link rel="alternate" hreflang="{html.escape(alt_code, quote=True)}" '
                    f'href="{html.escape(alt_url, quote=True)}" />'
                )
            if default_code in available_for_slug:
                x_default_url = _page_url(site_url, default_code, default_code, slug)
                meta_lines.append(
                    f'  <link rel="alternate" hreflang="x-default" href="{html.escape(x_default_url, quote=True)}" />'
                )

            # Google Scholar Highwire Press tags ONLY on monograph overview & PDF edition pages
            if slug in ("index", "pdfs"):
                if lang_code == "zh-CN":
                    scholar_title = SCHOLAR_ZH_TITLE
                    scholar_pdf = (
                        "AI-Benchmark-Book-zh-CN.pdf"
                        if "AI-Benchmark-Book-zh-CN.pdf" in ordered_pdfs
                        else (ordered_pdfs[0] if ordered_pdfs else "")
                    )
                    scholar_lang = "zh-CN"
                else:
                    scholar_title = SCHOLAR_EN_TITLE
                    scholar_pdf = (
                        arxiv_pdf_name
                        if arxiv_pdf_name in ordered_pdfs
                        else ("AI-Benchmark-Book.pdf" if "AI-Benchmark-Book.pdf" in ordered_pdfs else (ordered_pdfs[0] if ordered_pdfs else ""))
                    )
                    scholar_lang = "en"

                meta_lines.extend(
                    [
                        f'  <meta name="citation_title" content="{html.escape(scholar_title, quote=True)}" />',
                        f'  <meta name="citation_author" content="{html.escape(AUTHOR_CITATION, quote=True)}" />',
                        '  <meta name="citation_author_institution" content="The University of Texas at Austin" />',
                        '  <meta name="citation_author_institution" content="Benchmark Radar" />',
                        f'  <meta name="citation_publication_date" content="{PUBLICATION_DATE_SCHOLAR}" />',
                        f'  <meta name="citation_online_date" content="{PUBLICATION_DATE_SCHOLAR}" />',
                        f'  <meta name="citation_language" content="{scholar_lang}" />',
                        '  <meta name="citation_technical_report_institution" content="Benchmark Radar" />',
                    ]
                )
                if scholar_pdf:
                    meta_lines.append(
                        f'  <meta name="citation_pdf_url" content="{html.escape(f"{base}/{scholar_pdf}", quote=True)}" />'
                    )

            # OpenGraph & X/Twitter social cards
            og_alt = SCHOLAR_ZH_TITLE if lang_code == "zh-CN" else SCHOLAR_EN_TITLE
            meta_lines.extend(
                [
                    f'  <meta property="og:title" content="{html.escape(og_title, quote=True)}" />',
                    f'  <meta property="og:description" content="{html.escape(description, quote=True)}" />',
                    f'  <meta property="og:type" content="{og_type}" />',
                    f'  <meta property="og:url" content="{html.escape(canonical_url, quote=True)}" />',
                    f'  <meta property="og:site_name" content="{html.escape(site_name, quote=True)}" />',
                    f'  <meta property="og:locale" content="{og_locale}" />',
                ]
            )
            for alt_loc in alt_og_locales:
                meta_lines.append(f'  <meta property="og:locale:alternate" content="{alt_loc}" />')
            meta_lines.extend(
                [
                    f'  <meta property="og:image" content="{html.escape(og_image_url, quote=True)}" />',
                    '  <meta property="og:image:width" content="1200" />',
                    '  <meta property="og:image:height" content="630" />',
                    f'  <meta property="og:image:alt" content="{html.escape(og_alt, quote=True)}" />',
                    '  <meta name="twitter:card" content="summary_large_image" />',
                    f'  <meta name="twitter:title" content="{html.escape(og_title, quote=True)}" />',
                    f'  <meta name="twitter:description" content="{html.escape(description, quote=True)}" />',
                    f'  <meta name="twitter:image" content="{html.escape(og_image_url, quote=True)}" />',
                ]
            )

            jsonld_obj = _build_page_jsonld(
                site_url=site_url,
                repo_url=repo_url,
                lang_code=lang_code,
                default_code=default_code,
                slug=slug,
                page_title=h1_title,
                description=description,
                canonical_url=canonical_url,
                chapter_catalogue=ch_list_stems,
                staged_pdfs=ordered_pdfs,
                chapter_position=ch_pos_map.get(slug),
            )
            jsonld_str = json.dumps(jsonld_obj, ensure_ascii=False, indent=2).replace("</", "<\\/")
            meta_lines.append('  <script type="application/ld+json">')
            for jline in jsonld_str.splitlines():
                meta_lines.append(f"  {jline}")
            meta_lines.append("  </script>")
            if html_path == site_dir / "index.html":
                meta_lines.append('  <meta name="google-site-verification" content="Gy8m7AES1o1hoZYd3foXTz-lSrKT1pKOE3lxmX8gOAA" />')
            meta_lines.append('  <script src="/clarity.js" defer></script>')
            meta_lines.append("  <!-- ai-benchmark-book-seo:end -->")

            injection = "\n".join(meta_lines) + "\n"
            if "</head>" in cleaned_html:
                enriched_html = cleaned_html.replace("</head>", f"{injection}</head>", 1)
            else:
                enriched_html = cleaned_html + "\n" + injection
            html_path.write_text(enriched_html, encoding="utf-8")

    # Write llms.txt, robots.txt, and deterministic hreflang + PDF sitemap.xml
    chapters_stems_by_lang = {
        code: [(Path(fname).stem, title) for fname, title in entries]
        for code, entries in chapters_by_lang.items()
    }
    write_llms_txt(
        site_dir=site_dir,
        site_url=site_url,
        repo_url=repo_url,
        default_code=default_code,
        active_codes=active_codes,
        chapters_by_lang=chapters_stems_by_lang,
        staged_pdfs=ordered_pdfs,
    )
    write_robots_txt(site_dir, site_url)
    write_sitemap_xml(
        site_dir=site_dir,
        site_url=site_url,
        default_code=default_code,
        active_codes=active_codes,
        slugs_by_lang=slugs_by_lang,
        staged_pdfs=ordered_pdfs,
    )


# ---------------------------------------------------------------------------
# 1200x630 OpenGraph Social Card Builder (`--build-og-cards`)
# ---------------------------------------------------------------------------


def _render_og_card_html(lang: str) -> str:
    if lang == "zh":
        kicker = "开源 15 章定量评测专著 · v0.2.0 · 中英双语 + 零依赖 Python 计算器"
        title = "从零到一理解 AI Benchmark"
        subtitle = "定量分析、能力分级与评测设计"
        stats = [
            ("38,904 / 4,530", "每日发现实体 / 共享目录评测集"),
            ("81.1% · 1 / 4,525", "L0–L2 单一已知答案 · 仅 1 个达 L9+"),
            ("15.0 → 3.8 月", "静态评测集中位饱和半衰期缩水 75%"),
            ("2.7× · +21.9 pp", "McNemar 样本缩减 · 未校准裁判虚高"),
        ]
        pills = "五层测量栈 · BFE 1.1 (L0–L12) · pass@k vs pass^k · 数据污染 · Rogan-Gladen 校准 · 轨迹湖压缩"
        domain = "ai-benchmark-book.com/zh-CN/"
    else:
        kicker = "OPEN-SOURCE 15-CHAPTER MONOGRAPH · v0.2.0 · EN / 简体中文 + PYTHON CALCULATORS"
        title = "Understanding AI Benchmarks"
        subtitle = "Quantitative Analysis, Capability Taxonomy, and Evaluation Design"
        stats = [
            ("38,904 / 4,530", "Discovery entities / Shared catalog benchmarks"),
            ("81.1% · 1 / 4,525", "L0–L2 single known answer · 1 reaches L9+"),
            ("15.0 → 3.8 mo", "Median static benchmark half-life (−75%)"),
            ("2.7× · +21.9 pp", "McNemar power gain · Uncalibrated judge bias"),
        ]
        pills = "5-Layer Stack · BFE 1.1 (L0–L12) · pass@k vs pass^k · Contamination · Rogan-Gladen · Trace Lakes"
        domain = "ai-benchmark-book.com"

    cards_html = "".join(
        f'<div class="stat"><div class="val">{html.escape(v)}</div><div class="lbl">{html.escape(l)}</div></div>'
        for v, l in stats
    )
    return f"""<!doctype html>
<html lang="{'zh-CN' if lang == 'zh' else 'en'}">
<head>
<meta charset="utf-8" />
<style>
  @page {{ size: 1200px 630px; margin: 0; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1200px;
    height: 630px;
    overflow: hidden;
    background: radial-gradient(circle at 88% 14%, #1e3a8a 0%, #0f172a 52%, #090d16 100%);
    color: #f8fafc;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
  }}
  .frame {{
    width: 1200px;
    height: 630px;
    padding: 46px 56px 40px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    border: 1px solid rgba(148, 163, 184, 0.22);
  }}
  .kicker {{
    display: inline-block;
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #38bdf8;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.32);
    border-radius: 999px;
    padding: 7px 16px;
    margin-bottom: 18px;
  }}
  h1 {{
    font-size: {'54px' if lang == 'zh' else '56px'};
    line-height: 1.12;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #ffffff;
    margin-bottom: 10px;
  }}
  .sub {{
    font-size: {'27px' if lang == 'zh' else '26px'};
    font-weight: 500;
    color: #cbd5e1;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin: 22px 0 18px;
  }}
  .stat {{
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 14px;
    padding: 18px 18px 16px;
  }}
  .val {{
    font-size: 26px;
    font-weight: 800;
    color: #fbbf24;
    margin-bottom: 7px;
    letter-spacing: -0.01em;
  }}
  .lbl {{
    font-size: 14.5px;
    line-height: 1.35;
    color: #cbd5e1;
  }}
  .footer {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 16px;
    border-top: 1px solid rgba(148, 163, 184, 0.2);
    font-size: 16px;
    color: #94a3b8;
  }}
  .pills {{
    color: #e2e8f0;
    font-size: 15px;
    font-weight: 500;
  }}
  .domain {{
    font-weight: 700;
    color: #38bdf8;
    font-size: 20px;
  }}
</style>
</head>
<body>
  <div class="frame">
    <div>
      <div class="kicker">{html.escape(kicker)}</div>
      <h1>{html.escape(title)}</h1>
      <div class="sub">{html.escape(subtitle)}</div>
    </div>
    <div class="grid">{cards_html}</div>
    <div class="footer">
      <div class="pills">{html.escape(pills)}</div>
      <div class="domain">{html.escape(domain)}</div>
    </div>
  </div>
</body>
</html>
"""


def build_og_cards(out_dir: Path) -> list[Path]:
    scripts_dir = Path(__file__).resolve().parent
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    import build_promo_card  # noqa: E402

    out_dir.mkdir(parents=True, exist_ok=True)
    built: list[Path] = []
    for lang, fname in (("en", "og-card-en.png"), ("zh", "og-card-zh.png")):
        out_png = out_dir / fname
        build_promo_card.render_png(
            _render_og_card_html(lang),
            out_png,
            width_px=1200,
            height_px=630,
            scale=1,
        )
        built.append(out_png)
    return built


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build OG preview cards for ai-benchmark-book.")
    parser.add_argument(
        "--build-og-cards",
        action="store_true",
        help="Render 1200x630 docs/assets/og-card-en.png and docs/assets/og-card-zh.png.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "docs" / "assets",
        help="Output directory for OG card PNGs (default: docs/assets).",
    )
    args = parser.parse_args(argv)
    if args.build_og_cards:
        for png in build_og_cards(args.out_dir):
            print(f"Built {png} ({png.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
