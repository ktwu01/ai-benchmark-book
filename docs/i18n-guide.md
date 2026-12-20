# Multi-Language Translation & Localization Guide (`i18n`)

`ai-benchmark-book` uses a manifest-driven multi-language pipeline modeled on [`bojieli/ai-agent-book`](https://github.com/bojieli/ai-agent-book). Adding a new language requires **one chapter folder + one entry in [`i18n/languages.json`](../i18n/languages.json)**—with zero changes to the PDF compiler, MkDocs site builder, or CI workflows.

---

## 1. Configured & Planned Locale Layout

| Locale Code | Display Name | Chapters Folder | Localized Overview | Output PDF | Web Route | MkDocs Material UI Code |
|---|---|---|---|---|---|---|
| `en` *(default)* | `English` | `chapters/` | `README.md` | `AI-Benchmark-Book.pdf` | `/` | `en` |
| `zh-CN` | `简体中文` | `book-zh/` | `docs/zh-CN/README.md` | `AI-Benchmark-Book-zh-CN.pdf` | `/zh-CN/` | `zh` |
| `zh-TW` *(ready)* | `繁體中文` | `book-zhtw/` | `docs/zh-TW/README.md` | `AI-Benchmark-Book-zh-TW.pdf` | `/zh-TW/` | `zh-TW` |
| `ja` *(ready)* | `日本語` | `book-ja/` | `docs/ja/README.md` | `AI-Benchmark-Book-ja.pdf` | `/ja/` | `ja` |
| `ko` *(ready)* | `한국어` | `book-ko/` | `docs/ko/README.md` | `AI-Benchmark-Book-ko.pdf` | `/ko/` | `ko` |
| `es` *(ready)* | `Español` | `book-es/` | `docs/es/README.md` | `AI-Benchmark-Book-es.pdf` | `/es/` | `es` |

Both `scripts/build_pdf.py` and `scripts/build_site.py` automatically detect **active languages**—defined as entries in `i18n/languages.json` whose `chapters_dir` exists on disk and contains Markdown chapters.

---

## 2. Contributor Workflow: Adding a New Language in 4 Steps

### Step 1: Copy the Canonical English Chapter Filenames
Create the new chapter folder (for example `book-ja/`) with **identical filenames** to `chapters/`:

```bash
mkdir -p book-ja docs/ja
cp chapters/*.md book-ja/
cp README.md docs/ja/README.md
```

Every chapter filename (`00-preface.md`, `01-measurement-stack.md`, …) **must match `chapters/` 1-to-1**. Never rename chapter slugs: both the web language switcher and automated SVG diagram injector key off the chapter filename prefix (`01-`, `02-`, `03-`, `10-`, `11-`).

### Step 2: Register the Locale in `i18n/languages.json`
Add a block under `"languages"` in [`i18n/languages.json`](../i18n/languages.json) containing:
- `code`, `name`, `material_language` (the MkDocs Material theme locale, e.g. `zh`, `zh-TW`, `ja`, `ko`, `es`), `html_lang`
- `chapters_dir` (e.g. `"book-ja"`), `readme` (e.g. `"docs/ja/README.md"`), `pdf` (e.g. `"AI-Benchmark-Book-ja.pdf"`)
- `book`: localized monograph cover title, subtitle, kicker template (`{chapters}` placeholder), metadata line, running top-right header, and bottom-left footer
- `web`: localized navigation group labels and PDF & arXiv Editions download-page copy
- `diagrams`: localized titles and subtitles for the five inline vector SVG diagrams (`"01"`, `"02"`, `"03"`, `"10"`, `"11"`)

### Step 3: Translate Chapters Preserving Math, Code, and Quantitative Facts
- Keep all `$...$` and `$$...$$` LaTeX math expressions intact and balanced.
- Keep `calculations/calc.py` CLI invocations, flags, and code blocks exact.
- Keep all quantitative figures, signs, decimal places, and thousands commas exact (`33,735`, `4,631`, `74.0%`, `-18 pp`).
- Optional GitHub navigation headers wrapped in `<!-- book-nav-start -->...<!-- book-nav-end -->` (or top `← [` / `Language:` / `语言：` lines) are permitted for GitHub browsing and are automatically stripped when building print PDFs and MkDocs web pages.

### Step 4: Run Parity Checks, Build PDFs, and Build the Web Site

```bash
# 1. Verify filename parity, H1 headings, relative links, math delimiters, and terminology
python3 scripts/check_i18n.py

# 2. Build all active language PDFs (or pass --lang zh-CN)
python3 scripts/build_pdf.py --lang all

# 3. Stage multi-language docs and run `mkdocs build --strict -d _site`
python3 scripts/build_site.py

# 4. Run the full unit test suite
python3 -m unittest discover -s tests -v
```

> **Font Note for CJK / Non-Latin Scripts:** Install Noto CJK fonts (`sudo apt-get install -y fonts-noto-cjk` on Ubuntu/Debian) so WeasyPrint embeds crisp serif (`Noto Serif CJK SC`), sans-serif (`Noto Sans CJK SC`), and monospace (`Noto Sans Mono CJK SC`) glyphs.

---

## 3. Simplified Chinese (`zh-CN`) Terminology Contract

All Simplified Chinese files (`book-zh/*.md`, `docs/zh-CN/README.md`, and `zh-CN` labels in `i18n/languages.json`) are enforced by `scripts/check_i18n.py`:

1. **Keep `"benchmark"` in English** across Chinese prose, tables, and headings (e.g., `AI benchmark`, `benchmark 半衰期`, `benchmark 饱和`), **except** in George Box's aphorism `所有基准都是错的，但有些有用`. Never translate `benchmark` as `基准`, and always use **`基线`** for `baseline`.
2. **Preserve Arabic numerals verbatim**: Use Arabic chapter and band numbers (`第 1 章` … `第 13 章`, `第 1 档` … `第 4 档`), standard ASCII digits, exact decimal percentages (`74.0%`), and thousands commas (`33,735`, `4,631`).
3. **Official Benchmarks' First Exam (BFE 1.0) Chinese Terms**:
   - **Bands**:
     - `第 1 档：单一已知答案（L0–L2）`
     - `第 2 档：环境中工作（L3–L5）`
     - `第 3 档：已知结果的研究与元检验（L6–L8）`
     - `第 4 档：未知答案（L9–L12）`
   - **13 Levels (`L0–L12`)**:
     - `L0 检索` · `L1 小测` · `L2 专家题`
     - `L3 真实编程` · `L4 长程智能体任务` · `L5 完整工作`
     - `L6 检验测试` · `L7 复现研究`（`复现` / `重新发现`）· `L8 自我改进`
     - `L9 开放问题` · `L10 未知事实` · `L11 混沌系统` · `L12 拉普拉斯妖`
     - Non-rung labels: `未定级` (`unclassified`), `元评测` (`meta-evaluation`)
