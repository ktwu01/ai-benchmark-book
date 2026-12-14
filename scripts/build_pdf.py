#!/usr/bin/env python3
"""Build AI-Benchmark-Book.pdf directly from chapters/*.md using WeasyPrint.

Zero third-party Python dependencies (uses stdlib + `weasyprint` CLI).
Asserts that the compiled PDF is exactly 10 pages.
"""

from __future__ import annotations

import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHAPTERS_DIR = ROOT / "chapters"
BUILD_DIR = ROOT / "build"
OUTPUT_PDF = ROOT / "AI-Benchmark-Book.pdf"

# Clean typographic rendering for the inline/display LaTeX expressions used in the chapters.
DISPLAY_MATH_MAP = {
    r"\text{SE}(\hat{p}) = \sqrt{\frac{\hat{p}(1-\hat{p})}{n}}": (
        "SE(<i>p&#770;</i>) &nbsp;=&nbsp; &radic;[ <i>p&#770;</i>(1 &minus; <i>p&#770;</i>) / <i>n</i> ]"
    ),
    r"n_{\text{eff}} = \frac{n}{1 + (m - 1)\rho}": (
        "<i>n</i><sub>eff</sub> &nbsp;=&nbsp; <i>n</i> / [ 1 + (<i>m</i> &minus; 1)&rho; ]"
    ),
    r"\text{pass@}k = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}": (
        "pass@<i>k</i> &nbsp;=&nbsp; 1 &minus; C(<i>n</i> &minus; <i>c</i>, <i>k</i>) / C(<i>n</i>, <i>k</i>)"
    ),
    r"\text{pass}^k = p^k": "pass<sup><i>k</i></sup> &nbsp;=&nbsp; <i>p</i><sup><i>k</i></sup>",
    r"H(t) = C - s(t)": "<i>H</i>(<i>t</i>) &nbsp;=&nbsp; <i>C</i> &minus; <i>s</i>(<i>t</i>)",
    r"\hat{p}_{\text{true}} = \frac{\hat{p}_{\text{obs}} + q_0 - 1}{q_1 + q_0 - 1}": (
        "<i>p&#770;</i><sub>true</sub> &nbsp;=&nbsp; "
        "(<i>p&#770;</i><sub>obs</sub> + <i>q</i><sub>0</sub> &minus; 1) / "
        "(<i>q</i><sub>1</sub> + <i>q</i><sub>0</sub> &minus; 1)"
    ),
}

INLINE_MATH_MAP = {
    r"D": "<i>D</i>",
    r"S": "<i>S</i>",
    r"H": "<i>H</i>",
    r"V": "<i>V</i>",
    r"M": "<i>M</i>",
    r"p": "<i>p</i>",
    r"t": "<i>t</i>",
    r"n": "<i>n</i>",
    r"c": "<i>c</i>",
    r"k": "<i>k</i>",
    r"m": "<i>m</i>",
    r"C": "<i>C</i>",
    r"\rho": "&rho;",
    r"\Delta": "&Delta;",
    r"f(\text{Model})": "<i>f</i>(Model)",
    r"f(\text{Model}, D, S, H, V, M, t)": "<i>f</i>(Model, <i>D</i>, <i>S</i>, <i>H</i>, <i>V</i>, <i>M</i>, <i>t</i>)",
    r"\hat{p}": "<i>p&#770;</i>",
    r"\hat{p} = 0.70": "<i>p&#770;</i> = 0.70",
    r"\sqrt{n}": "&radic;<i>n</i>",
    r"\hat{p}_1": "<i>p&#770;</i><sub>1</sub>",
    r"\hat{p}_2": "<i>p&#770;</i><sub>2</sub>",
    r"d = P(A\text{ pass}, B\text{ fail}) + P(A\text{ fail}, B\text{ pass})": (
        "<i>d</i> = <i>P</i>(<i>A</i> pass, <i>B</i> fail) + <i>P</i>(<i>A</i> fail, <i>B</i> pass)"
    ),
    r"\alpha = 0.05": "&alpha; = 0.05",
    r"d = 0.15": "<i>d</i> = 0.15",
    r"d=0.15": "<i>d</i>=0.15",
    r"\rho = 0.30": "&rho; = 0.30",
    r"n_{\text{eff}} = 500 / 3.7 \approx 135": "<i>n</i><sub>eff</sub> = 500 / 3.7 &approx; 135",
    r"p = c/n": "<i>p</i> = <i>c</i>/<i>n</i>",
    r"n=16, c=8": "<i>n</i>=16, <i>c</i>=8",
    r"p50": "<i>p</i>50",
    r"p95": "<i>p</i>95",
    r"p50/p95": "<i>p</i>50/<i>p</i>95",
    r"t_{1/2}": "<i>t</i><sub>1/2</sub>",
    r"H(t_0)": "<i>H</i>(<i>t</i><sub>0</sub>)",
    r"H(t) = H(t_0)e^{-\lambda t}": "<i>H</i>(<i>t</i>) = <i>H</i>(<i>t</i><sub>0</sub>)<i>e</i><sup>&minus;&lambda;<i>t</i></sup>",
    r"t_{1/2} = \frac{\ln 2}{\lambda}": "<i>t</i><sub>1/2</sub> = ln(2) / &lambda;",
    r"C=100\%": "<i>C</i>=100%",
    r"s(t_0) + 0.5\,(C - s(t_0))": "<i>s</i>(<i>t</i><sub>0</sub>) + 0.5(<i>C</i> &minus; <i>s</i>(<i>t</i><sub>0</sub>))",
    r"\tau^2": "&tau;<sup>2</sup>",
    r"q_1 = P(\text{Judge}=1 \mid \text{True}=1)": "<i>q</i><sub>1</sub> = <i>P</i>(Judge=1 | True=1)",
    r"q_0 = P(\text{Judge}=0 \mid \text{True}=0)": "<i>q</i><sub>0</sub> = <i>P</i>(Judge=0 | True=0)",
    r"m_1": "<i>m</i><sub>1</sub>",
    r"m_0": "<i>m</i><sub>0</sub>",
    r"\hat{p}_{\text{obs}} = p\,q_1 + (1-p)(1-q_0)": "<i>p&#770;</i><sub>obs</sub> = <i>p</i><i>q</i><sub>1</sub> + (1&minus;<i>p</i>)(1&minus;<i>q</i><sub>0</sub>)",
    r"q_1 = 0.95, q_0 = 0.70": "<i>q</i><sub>1</sub> = 0.95, <i>q</i><sub>0</sub> = 0.70",
    r"n=500": "<i>n</i>=500",
    r"m_1=m_0=100": "<i>m</i><sub>1</sub>=<i>m</i><sub>0</sub>=100",
    r"\hat{p}_{\text{obs}}": "<i>p&#770;</i><sub>obs</sub>",
    r"q_1": "<i>q</i><sub>1</sub>",
    r"q_0": "<i>q</i><sub>0</sub>",
    r"\hat{p}_{\text{true}}": "<i>p&#770;</i><sub>true</sub>",
    r"q_0 = 0.70": "<i>q</i><sub>0</sub> = 0.70",
    r"m \ge 100": "<i>m</i> &ge; 100",
    r"q_1, q_0": "<i>q</i><sub>1</sub>, <i>q</i><sub>0</sub>",
    r"H(t)": "<i>H</i>(<i>t</i>)",
}

# Inline SVG diagram for Chapter 1 (The 5-Layer Measurement Stack)
STACK_SVG = """
<div class="diagram">
  <svg viewBox="0 0 680 74" width="100%" height="66" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
      </marker>
    </defs>
    <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" text-anchor="middle">
      <rect x="4" y="10" width="118" height="52" rx="6" fill="#eff6ff" stroke="#1e3a5f" stroke-width="1.3"/>
      <text x="63" y="32" font-size="10.5" font-weight="700" fill="#1e3a5f">1. Task Dist. (D)</text>
      <text x="63" y="48" font-size="8.5" fill="#475569">Items &amp; split</text>

      <line x1="122" y1="36" x2="140" y2="36" stroke="#475569" stroke-width="1.3" marker-end="url(#arrow)"/>

      <rect x="142" y="10" width="118" height="52" rx="6" fill="#eff6ff" stroke="#1e3a5f" stroke-width="1.3"/>
      <text x="201" y="32" font-size="10.5" font-weight="700" fill="#1e3a5f">2. Scaffold (S)</text>
      <text x="201" y="48" font-size="8.5" fill="#475569">Prompt &amp; tools</text>

      <line x1="260" y1="36" x2="278" y2="36" stroke="#475569" stroke-width="1.3" marker-end="url(#arrow)"/>

      <rect x="280" y="10" width="118" height="52" rx="6" fill="#eff6ff" stroke="#1e3a5f" stroke-width="1.3"/>
      <text x="339" y="32" font-size="10.5" font-weight="700" fill="#1e3a5f">3. Harness (H)</text>
      <text x="339" y="48" font-size="8.5" fill="#475569">Sandbox &amp; parser</text>

      <line x1="398" y1="36" x2="416" y2="36" stroke="#475569" stroke-width="1.3" marker-end="url(#arrow)"/>

      <rect x="418" y="10" width="118" height="52" rx="6" fill="#eff6ff" stroke="#1e3a5f" stroke-width="1.3"/>
      <text x="477" y="32" font-size="10.5" font-weight="700" fill="#1e3a5f">4. Verifier (V)</text>
      <text x="477" y="48" font-size="8.5" fill="#475569">Tests / Judge</text>

      <line x1="536" y1="36" x2="554" y2="36" stroke="#475569" stroke-width="1.3" marker-end="url(#arrow)"/>

      <rect x="556" y="10" width="120" height="52" rx="6" fill="#1e3a5f" stroke="#1e3a5f" stroke-width="1.3"/>
      <text x="616" y="32" font-size="10.5" font-weight="700" fill="#ffffff">5. Metric (M)</text>
      <text x="616" y="48" font-size="8.5" fill="#cbd5e1">Reported score</text>
    </g>
  </svg>
</div>
"""


def render_inline(text: str) -> str:
    """Convert inline markdown (code, math, links, bold, italic) to HTML."""
    tokens: list[str] = []

    def stash(fragment: str) -> str:
        idx = len(tokens)
        tokens.append(fragment)
        return f"\x00TOK{idx}\x00"

    # 1. Inline code
    def repl_code(m: re.Match[str]) -> str:
        return stash(f"<code>{html.escape(m.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", repl_code, text)

    # 2. Inline math ($...$) — avoid currency like $1.20 or $0.001
    def repl_math(m: re.Match[str]) -> str:
        expr = m.group(1).strip()
        if expr in INLINE_MATH_MAP:
            return stash(f'<span class="math">{INLINE_MATH_MAP[expr]}</span>')
        # Fallback clean formatting
        cleaned = html.escape(expr)
        return stash(f'<span class="math"><i>{cleaned}</i></span>')

    text = re.sub(r"(?<!\\)\$(?!\d)([^$\n]+?)(?<!\s)\$", repl_math, text)

    # 3. Links [label](url)
    def repl_link(m: re.Match[str]) -> str:
        label = html.escape(m.group(1))
        url = html.escape(m.group(2))
        return stash(f'<a href="{url}">{label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # Escape remaining HTML
    text = html.escape(text)

    # 4. Bold and italic
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)

    # Restore tokens
    for idx, frag in enumerate(tokens):
        text = text.replace(f"\x00TOK{idx}\x00", frag)
    return text


def md_to_html(md_text: str, is_preface: bool = False, is_ch1: bool = False) -> str:
    lines = md_text.strip().splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    inserted_stack = False

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Display math $$...$$
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            expr = stripped[2:-2].strip()
            rendered = DISPLAY_MATH_MAP.get(expr, html.escape(expr))
            out.append(f'<div class="math-block">{rendered}</div>')
            i += 1
            continue

        # Headings
        if stripped.startswith("# "):
            title = stripped[2:].strip()
            if is_preface:
                out.append(
                    """
                    <div class="cover-banner">
                      <div class="cover-kicker">OPEN-SOURCE 10-PAGE MONOGRAPH · v0.1</div>
                      <div class="cover-title">Understanding AI Benchmarks</div>
                      <div class="cover-subtitle">Quantitative Analysis and Evaluation Design</div>
                      <div class="cover-meta">ktwu01 &nbsp;·&nbsp; Companion code: <code>calculations/calc.py</code> &nbsp;·&nbsp; github.com/ktwu01/ai-benchmark-book</div>
                    </div>
                    """
                )
                out.append(f'<h1 class="preface-h1">{render_inline(title)}</h1>')
            else:
                out.append(f"<h1>{render_inline(title)}</h1>")
            i += 1
            continue

        if stripped.startswith("## "):
            heading = stripped[3:].strip()
            out.append(f"<h2>{render_inline(heading)}</h2>")
            if is_ch1 and not inserted_stack and "Measurement Stack" in heading:
                out.append(STACK_SVG)
                inserted_stack = True
            i += 1
            continue

        # Blockquote
        if stripped.startswith("> "):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith("> "):
                bq_lines.append(lines[i].strip()[2:])
                i += 1
            out.append(f"<blockquote>{render_inline(' '.join(bq_lines))}</blockquote>")
            continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            align_spec = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            aligns = []
            for a in align_spec:
                if a.endswith(":") and a.startswith(":"):
                    aligns.append("center")
                elif a.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            i += 2
            rows: list[list[str]] = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            th_html = "".join(
                f'<th style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{render_inline(c)}</th>'
                for idx, c in enumerate(header_cells)
            )
            body_html = []
            for r in rows:
                tds = "".join(
                    f'<td style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{render_inline(c)}</td>'
                    for idx, c in enumerate(r)
                )
                body_html.append(f"<tr>{tds}</tr>")
            out.append(f"<table><thead><tr>{th_html}</tr></thead><tbody>{''.join(body_html)}</tbody></table>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                items.append(f"<li>{render_inline(item_text)}</li>")
                i += 1
            out.append(f"<ol>{''.join(items)}</ol>")
            continue

        # Unordered list (supports indented $$ math inside list item)
        if stripped.startswith("- "):
            items = []
            while i < n and lines[i].strip().startswith("- "):
                item_text = lines[i].strip()[2:]
                i += 1
                sub_blocks: list[str] = []
                while i < n and lines[i].startswith("  ") and lines[i].strip():
                    sub = lines[i].strip()
                    if sub.startswith("$$") and sub.endswith("$$"):
                        expr = sub[2:-2].strip()
                        sub_blocks.append(
                            f'<div class="math-block compact">{DISPLAY_MATH_MAP.get(expr, html.escape(expr))}</div>'
                        )
                    else:
                        sub_blocks.append(f"<div class='list-cont'>{render_inline(sub)}</div>")
                    i += 1
                items.append(f"<li>{render_inline(item_text)}{''.join(sub_blocks)}</li>")
            out.append(f"<ul>{''.join(items)}</ul>")
            continue

        # Paragraph
        para_lines = [stripped]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", ">", "|", "-", "```", "$$"))
            and not re.match(r"^\d+\.\s+", lines[i].strip())
        ):
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


CSS = """
@page {
  size: letter;
  margin: 0.56in 0.62in 0.58in 0.62in;
  @top-right {
    content: "Understanding AI Benchmarks";
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    font-size: 7.5pt;
    color: #64748b;
  }
  @bottom-left {
    content: "github.com/ktwu01/ai-benchmark-book";
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    font-size: 7.5pt;
    color: #64748b;
  }
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    font-size: 7.5pt;
    font-weight: 600;
    color: #334155;
  }
}

@page :first {
  @top-right { content: normal; }
}

* { box-sizing: border-box; }

body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
  font-size: 9.2pt;
  line-height: 1.42;
  color: #0f172a;
  margin: 0;
  padding: 0;
}

section.chapter {
  page-break-before: always;
}

section.chapter.first {
  page-break-before: avoid;
}

.cover-banner {
  background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
  color: #ffffff;
  padding: 15px 18px;
  border-radius: 7px;
  margin-bottom: 12px;
}

.cover-kicker {
  font-size: 7.2pt;
  letter-spacing: 1.1px;
  text-transform: uppercase;
  color: #93c5fd;
  font-weight: 700;
  margin-bottom: 3px;
}

.cover-title {
  font-size: 20pt;
  font-weight: 800;
  letter-spacing: -0.3px;
  line-height: 1.15;
}

.cover-subtitle {
  font-size: 10.8pt;
  color: #e2e8f0;
  margin-top: 3px;
  font-weight: 400;
}

.cover-meta {
  font-size: 7.8pt;
  color: #cbd5e1;
  margin-top: 8px;
}

.cover-meta code {
  background: rgba(255, 255, 255, 0.14);
  color: #ffffff;
  padding: 1px 4px;
  border-radius: 3px;
}

h1 {
  font-size: 14.5pt;
  font-weight: 800;
  color: #0f172a;
  border-bottom: 2px solid #1e3a5f;
  padding-bottom: 4px;
  margin: 0 0 8px 0;
  line-height: 1.2;
}

h1.preface-h1 {
  font-size: 12.2pt;
  border-bottom: 1.5px solid #cbd5e1;
  margin-bottom: 6px;
}

h2 {
  font-size: 10.6pt;
  font-weight: 700;
  color: #1e3a5f;
  margin: 10px 0 4px 0;
  line-height: 1.25;
}

p {
  margin: 0 0 6px 0;
}

ul, ol {
  margin: 3px 0 7px 0;
  padding-left: 17px;
}

li {
  margin-bottom: 3.5px;
}

.list-cont {
  margin-top: 2px;
}

a {
  color: #1d4ed8;
  text-decoration: none;
}

code {
  font-family: "SFMono-Regular", Menlo, Monaco, Consolas, monospace;
  font-size: 8.1pt;
  background: #f1f5f9;
  color: #0f172a;
  padding: 1px 3.5px;
  border-radius: 3px;
}

pre {
  background: #0f172a;
  color: #f8fafc;
  padding: 6px 10px;
  border-radius: 5px;
  margin: 5px 0 7px 0;
  overflow: hidden;
}

pre code {
  background: transparent;
  color: #f8fafc;
  padding: 0;
  font-size: 8.2pt;
}

blockquote {
  margin: 7px 0;
  padding: 6px 10px;
  background: #eff6ff;
  border-left: 3.5px solid #1e3a5f;
  border-radius: 0 4px 4px 0;
  color: #1e293b;
  font-size: 8.8pt;
}

.math-block {
  text-align: center;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 5px;
  padding: 6px 10px;
  margin: 6px 0 7px 0;
  font-family: Georgia, "Times New Roman", serif;
  font-size: 10pt;
  color: #0f172a;
}

.math-block.compact {
  padding: 4px 8px;
  margin: 4px 0;
  font-size: 9.5pt;
}

.math {
  font-family: Georgia, "Times New Roman", serif;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin: 6px 0 8px 0;
  font-size: 8.1pt;
  line-height: 1.3;
}

thead tr {
  background: #1e3a5f;
  color: #ffffff;
}

th {
  padding: 4px 6px;
  font-weight: 600;
  border: 1px solid #1e3a5f;
}

th code {
  background: rgba(255, 255, 255, 0.16);
  color: #ffffff;
}

td {
  padding: 3.5px 6px;
  border: 1px solid #cbd5e1;
  vertical-align: top;
}

tbody tr:nth-child(even) {
  background: #f8fafc;
}

.diagram {
  margin: 5px 0 6px 0;
}
"""


def build() -> None:
    chapter_files = sorted(CHAPTERS_DIR.glob("*.md"))
    if len(chapter_files) != 10:
        raise RuntimeError(f"Expected 10 chapter files, found {len(chapter_files)}")

    sections: list[str] = []
    for idx, path in enumerate(chapter_files):
        text = path.read_text(encoding="utf-8")
        body = md_to_html(
            text,
            is_preface=(idx == 0),
            is_ch1=(idx == 1),
        )
        cls = "chapter first" if idx == 0 else "chapter"
        sections.append(f'<section class="{cls}">\n{body}\n</section>')

    full_html = (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        "  <title>Understanding AI Benchmarks</title>\n"
        f"  <style>{CSS}</style>\n"
        "</head>\n"
        "<body>\n"
        + "\n".join(sections)
        + "\n</body>\n</html>\n"
    )

    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    html_path = BUILD_DIR / "book.html"
    html_path.write_text(full_html, encoding="utf-8")

    weasyprint = shutil.which("weasyprint")
    if not weasyprint:
        raise RuntimeError("weasyprint CLI not found in PATH")

    subprocess.run([weasyprint, str(html_path), str(OUTPUT_PDF)], check=True)

    # Verify exact 10-page count if pdfinfo is available
    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo:
        info = subprocess.check_output([pdfinfo, str(OUTPUT_PDF)], text=True)
        m = re.search(r"Pages:\s+(\d+)", info)
        if m:
            pages = int(m.group(1))
            print(f"Built {OUTPUT_PDF.name}: {pages} pages")
            if pages != 10:
                raise RuntimeError(f"Expected exactly 10 pages, got {pages}")
            return
    print(f"Built {OUTPUT_PDF.name}")


if __name__ == "__main__":
    build()
