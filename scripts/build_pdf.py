#!/usr/bin/env python3
"""Build AI-Benchmark-Book.pdf directly from chapters/*.md using WeasyPrint.

Zero third-party Python dependencies (uses stdlib + `weasyprint` CLI).
Verifies that all 14 chapter files compile cleanly into AI-Benchmark-Book.pdf (pages >= 14).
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

# Clean typographic rendering for the display LaTeX expressions used in the chapters.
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
    r"B_{\text{naive}}(T) = \sum_{t=1}^{T}\bigl[\Delta + r(t-1)\Delta\bigr] = T\Delta\left(1 + \frac{r(T-1)}{2}\right), \qquad B_{\text{packed}}(T) = (1 + p)\,T\Delta": (
        "<i>B</i><sub>naive</sub>(<i>T</i>) &nbsp;=&nbsp; &Sigma;<sub><i>t</i>=1..<i>T</i></sub> "
        "[ &Delta; + <i>r</i>(<i>t</i> &minus; 1)&Delta; ] &nbsp;=&nbsp; "
        "<i>T</i>&Delta;(1 + <i>r</i>(<i>T</i> &minus; 1) / 2), "
        "&nbsp;&nbsp;&nbsp;&nbsp; "
        "<i>B</i><sub>packed</sub>(<i>T</i>) &nbsp;=&nbsp; (1 + <i>p</i>)<i>T</i>&Delta;"
    ),
    r"R_{\text{silent}} = p_{\text{self}}\,\delta_{\text{omit}}(1 - p_{\text{omit}})(1 - r_{\text{audit}})": (
        "<i>R</i><sub>silent</sub> &nbsp;=&nbsp; "
        "<i>p</i><sub>self</sub> &middot; &delta;<sub>omit</sub>"
        "(1 &minus; <i>p</i><sub>omit</sub>)(1 &minus; <i>r</i><sub>audit</sub>)"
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
    r"T": "<i>T</i>",
    r"n": "<i>n</i>",
    r"c": "<i>c</i>",
    r"k": "<i>k</i>",
    r"m": "<i>m</i>",
    r"C": "<i>C</i>",
    r"d": "<i>d</i>",
    r"A": "<i>A</i>",
    r"B": "<i>B</i>",
    r"B, C, D": "<i>B, C, D</i>",
    r"A = B \to C \to D": "<i>A</i> = <i>B</i> &rarr; <i>C</i> &rarr; <i>D</i>",
    r"\rho": "&rho;",
    r"\Delta": "&Delta;",
    r"T\Delta": "<i>T</i>&Delta;",
    r"\to": "&rarr;",
    r"\times": "&times;",
    r"\ge 2": "&ge; 2",
    r"\le 5": "&le; 5",
    r"O(T^2)": "<i>O</i>(<i>T</i><sup>2</sup>)",
    r"f(\text{Model})": "<i>f</i>(Model)",
    r"f(\text{Model}, D, S, H, V, M, t)": "<i>f</i>(Model, <i>D</i>, <i>S</i>, <i>H</i>, <i>V</i>, <i>M</i>, <i>t</i>)",
    r"\hat{p}": "<i>p&#770;</i>",
    r"\hat{p} = 0.70": "<i>p&#770;</i> = 0.70",
    r"\hat{p} \pm 1.96\,\text{SE}": "<i>p&#770;</i> &plusmn; 1.96 SE",
    r"\sqrt{n}": "&radic;<i>n</i>",
    r"\hat{p}_1": "<i>p&#770;</i><sub>1</sub>",
    r"\hat{p}_2": "<i>p&#770;</i><sub>2</sub>",
    r"d = P(A\text{ pass}, B\text{ fail}) + P(A\text{ fail}, B\text{ pass})": (
        "<i>d</i> = <i>P</i>(<i>A</i> pass, <i>B</i> fail) + <i>P</i>(<i>A</i> fail, <i>B</i> pass)"
    ),
    r"\alpha = 0.05": "&alpha; = 0.05",
    r"d = 0.15": "<i>d</i> = 0.15",
    r"d=0.15": "<i>d</i>=0.15",
    r"m = 10": "<i>m</i> = 10",
    r"\rho = 0.30": "&rho; = 0.30",
    r"n_{\text{eff}}": "<i>n</i><sub>eff</sub>",
    r"n_{\text{eff}} = 500 / 3.7 \approx 135": "<i>n</i><sub>eff</sub> = 500 / 3.7 &approx; 135",
    r"n_{\text{eff}} = \frac{n}{1 + (m - 1)\rho}": "<i>n</i><sub>eff</sub> = <i>n</i> / [1 + (<i>m</i>&minus;1)&rho;]",
    r"n_{\text{eff}} \approx 135": "<i>n</i><sub>eff</sub> &approx; 135",
    r"p_{\text{upper}} = 1 - 0.05^{1/n} \approx 3/n": "<i>p</i><sub>upper</sub> = 1 &minus; 0.05<sup>1/<i>n</i></sup> &approx; 3/<i>n</i>",
    r"p = c/n": "<i>p</i> = <i>c</i>/<i>n</i>",
    r"n=16, c=8": "<i>n</i>=16, <i>c</i>=8",
    r"k - 1": "<i>k</i> &minus; 1",
    r"p50": "<i>p</i>50",
    r"p95": "<i>p</i>95",
    r"p50/p95": "<i>p</i>50/<i>p</i>95",
    r"t_{1/2}": "<i>t</i><sub>1/2</sub>",
    r"H(t_0)": "<i>H</i>(<i>t</i><sub>0</sub>)",
    r"H(t)": "<i>H</i>(<i>t</i>)",
    r"H(t) = C - s(t)": "<i>H</i>(<i>t</i>) = <i>C</i> &minus; <i>s</i>(<i>t</i>)",
    r"H(t) = H(t_0)e^{-\lambda t}": "<i>H</i>(<i>t</i>) = <i>H</i>(<i>t</i><sub>0</sub>)<i>e</i><sup>&minus;&lambda;<i>t</i></sup>",
    r"t_{1/2} = \frac{\ln 2}{\lambda}": "<i>t</i><sub>1/2</sub> = ln(2) / &lambda;",
    r"C=100\%": "<i>C</i>=100%",
    r"C_{\text{eff}} = 1 - d": "<i>C</i><sub>eff</sub> = 1 &minus; <i>d</i>",
    r"C_{\text{eff}}": "<i>C</i><sub>eff</sub>",
    r"q_1 = P(\text{Judge}=1 \mid \text{True}=1)": "<i>q</i><sub>1</sub> = <i>P</i>(Judge=1 | True=1)",
    r"q_0 = P(\text{Judge}=0 \mid \text{True}=0)": "<i>q</i><sub>0</sub> = <i>P</i>(Judge=0 | True=0)",
    r"m_1": "<i>m</i><sub>1</sub>",
    r"m_0": "<i>m</i><sub>0</sub>",
    r"m_1, m_0": "<i>m</i><sub>1</sub>, <i>m</i><sub>0</sub>",
    r"\hat{p}_{\text{obs}} = p\,q_1 + (1-p)(1-q_0)": "<i>p&#770;</i><sub>obs</sub> = <i>p</i><i>q</i><sub>1</sub> + (1&minus;<i>p</i>)(1&minus;<i>q</i><sub>0</sub>)",
    r"q_1 = 0.95, q_0 = 0.70": "<i>q</i><sub>1</sub> = 0.95, <i>q</i><sub>0</sub> = 0.70",
    r"n=500": "<i>n</i>=500",
    r"m_1=m_0=100": "<i>m</i><sub>1</sub>=<i>m</i><sub>0</sub>=100",
    r"n=500, m_1=m_0=100": "<i>n</i>=500, <i>m</i><sub>1</sub>=<i>m</i><sub>0</sub>=100",
    r"\hat{p}_{\text{obs}}": "<i>p&#770;</i><sub>obs</sub>",
    r"q_1": "<i>q</i><sub>1</sub>",
    r"q_0": "<i>q</i><sub>0</sub>",
    r"\hat{p}_{\text{true}}": "<i>p&#770;</i><sub>true</sub>",
    r"q_0 = 0.70": "<i>q</i><sub>0</sub> = 0.70",
    r"m \ge 100": "<i>m</i> &ge; 100",
    r"q_1, q_0": "<i>q</i><sub>1</sub>, <i>q</i><sub>0</sub>",
    r"R \in \{0, 1, \text{NA}\}^{S \times I}": "<i>R</i> &isin; {0, 1, NA}<sup><i>S</i> &times; <i>I</i></sup>",
    r"\sigma^2_{\text{system}} + \sigma^2_{\text{task}} + \sigma^2_{\text{judge}} + \sigma^2_{\text{residual}}": (
        "&sigma;<sup>2</sup><sub>system</sub> + &sigma;<sup>2</sup><sub>task</sub> + "
        "&sigma;<sup>2</sup><sub>judge</sub> + &sigma;<sup>2</sup><sub>residual</sub>"
    ),
}

GREEK_AND_SYMBOLS = {
    r"\alpha": "&alpha;",
    r"\beta": "&beta;",
    r"\delta": "&delta;",
    r"\Delta": "&Delta;",
    r"\theta": "&theta;",
    r"\kappa": "&kappa;",
    r"\lambda": "&lambda;",
    r"\rho": "&rho;",
    r"\sigma": "&sigma;",
    r"\tau": "&tau;",
    r"\ge": "&ge;",
    r"\le": "&le;",
    r"\neq": "&ne;",
    r"\approx": "&approx;",
    r"\pm": "&plusmn;",
    r"\times": "&times;",
    r"\to": "&rarr;",
    r"\in": "&isin;",
    r"\mid": "|",
    r"\dots": "&hellip;",
    r"\%": "%",
    r"\{": "{",
    r"\}": "}",
    r"\,": " ",
}


def format_latex_fallback(expr: str) -> str:
    """Convert common inline LaTeX math macros cleanly to HTML."""
    s = html.escape(expr)
    s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\mathbf\{([^{}]*)\}", r"<strong>\1</strong>", s)
    s = re.sub(r"\\hat\{([A-Za-z])\}", r"<i>\1&#770;</i>", s)
    for k, v in GREEK_AND_SYMBOLS.items():
        s = s.replace(k, v)
    s = re.sub(r"\^\{([^{}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"\^([A-Za-z0-9])", r"<sup>\1</sup>", s)
    s = re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"_([A-Za-z0-9])", r"<sub>\1</sub>", s)
    return s


# Inline SVG diagram for Chapter 1 (The 5-Layer Measurement Stack)
STACK_SVG = """
<div class="diagram">
  <svg viewBox="0 0 680 70" width="100%" height="62" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#333333"/>
      </marker>
    </defs>
    <g font-family="Georgia, 'Times New Roman', serif" text-anchor="middle">
      <rect x="4" y="9" width="118" height="50" rx="3" fill="#ffffff" stroke="#222222" stroke-width="1.1"/>
      <text x="63" y="30" font-size="10.2" font-weight="700" fill="#111111">1. Task Dist. (D)</text>
      <text x="63" y="46" font-size="8.4" fill="#555555">Items &amp; split</text>

      <line x1="122" y1="34" x2="140" y2="34" stroke="#333333" stroke-width="1.1" marker-end="url(#arrow)"/>

      <rect x="142" y="9" width="118" height="50" rx="3" fill="#ffffff" stroke="#222222" stroke-width="1.1"/>
      <text x="201" y="30" font-size="10.2" font-weight="700" fill="#111111">2. Scaffold (S)</text>
      <text x="201" y="46" font-size="8.4" fill="#555555">Prompt &amp; tools</text>

      <line x1="260" y1="34" x2="278" y2="34" stroke="#333333" stroke-width="1.1" marker-end="url(#arrow)"/>

      <rect x="280" y="9" width="118" height="50" rx="3" fill="#ffffff" stroke="#222222" stroke-width="1.1"/>
      <text x="339" y="30" font-size="10.2" font-weight="700" fill="#111111">3. Harness (H)</text>
      <text x="339" y="46" font-size="8.4" fill="#555555">Sandbox &amp; parser</text>

      <line x1="398" y1="34" x2="416" y2="34" stroke="#333333" stroke-width="1.1" marker-end="url(#arrow)"/>

      <rect x="418" y="9" width="118" height="50" rx="3" fill="#ffffff" stroke="#222222" stroke-width="1.1"/>
      <text x="477" y="30" font-size="10.2" font-weight="700" fill="#111111">4. Verifier (V)</text>
      <text x="477" y="46" font-size="8.4" fill="#555555">Tests / Judge</text>

      <line x1="536" y1="34" x2="554" y2="34" stroke="#333333" stroke-width="1.1" marker-end="url(#arrow)"/>

      <rect x="556" y="9" width="120" height="50" rx="3" fill="#f3f3f3" stroke="#111111" stroke-width="1.4"/>
      <text x="616" y="30" font-size="10.2" font-weight="700" fill="#111111">5. Metric (M)</text>
      <text x="616" y="46" font-size="8.4" fill="#444444">Reported score</text>
    </g>
  </svg>
</div>
"""

# Inline SVG diagram for Chapter 2 (The Measurement-to-Decision Chain)
VALIDITY_CHAIN_SVG = """
<div class="diagram">
  <svg viewBox="0 0 680 66" width="100%" height="58" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="arrow2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#333333"/>
      </marker>
    </defs>
    <g font-family="Georgia, 'Times New Roman', serif" text-anchor="middle">
      <rect x="4" y="8" width="150" height="48" rx="3" fill="#ffffff" stroke="#222222" stroke-width="1.1"/>
      <text x="79" y="28" font-size="10.2" font-weight="700" fill="#111111">1. Observation</text>
      <text x="79" y="44" font-size="8.4" fill="#555555">Responses &amp; traces</text>

      <line x1="154" y1="32" x2="176" y2="32" stroke="#333333" stroke-width="1.1" marker-end="url(#arrow2)"/>

      <rect x="178" y="8" width="150" height="48" rx="3" fill="#ffffff" stroke="#222222" stroke-width="1.1"/>
      <text x="253" y="28" font-size="10.2" font-weight="700" fill="#111111">2. Construct</text>
      <text x="253" y="44" font-size="8.4" fill="#555555">Inferred capability</text>

      <line x1="328" y1="32" x2="350" y2="32" stroke="#333333" stroke-width="1.1" marker-end="url(#arrow2)"/>

      <rect x="352" y="8" width="150" height="48" rx="3" fill="#ffffff" stroke="#222222" stroke-width="1.1"/>
      <text x="427" y="28" font-size="10.2" font-weight="700" fill="#111111">3. Validity Evidence</text>
      <text x="427" y="44" font-size="8.4" fill="#555555">Coverage &amp; transfer</text>

      <line x1="502" y1="32" x2="524" y2="32" stroke="#333333" stroke-width="1.1" marker-end="url(#arrow2)"/>

      <rect x="526" y="8" width="150" height="48" rx="3" fill="#f3f3f3" stroke="#111111" stroke-width="1.4"/>
      <text x="601" y="28" font-size="10.2" font-weight="700" fill="#111111">4. Decision</text>
      <text x="601" y="44" font-size="8.4" fill="#444444">Shortlist vs. Deploy</text>
    </g>
  </svg>
</div>
"""

# Inline SVG diagram for Chapter 10 (Find -> Cut -> Build -> Run)
AUTHORING_LOOP_SVG = """
<div class="diagram">
  <svg viewBox="0 0 680 66" width="100%" height="58" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="arrow3" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#333333"/>
      </marker>
    </defs>
    <g font-family="Georgia, 'Times New Roman', serif" text-anchor="middle">
      <rect x="4" y="8" width="150" height="48" rx="3" fill="#ffffff" stroke="#222222" stroke-width="1.1"/>
      <text x="79" y="28" font-size="10.2" font-weight="700" fill="#111111">1. Find</text>
      <text x="79" y="44" font-size="8.4" fill="#555555">Mine real failure logs</text>

      <line x1="154" y1="32" x2="176" y2="32" stroke="#333333" stroke-width="1.1" marker-end="url(#arrow3)"/>

      <rect x="178" y="8" width="150" height="48" rx="3" fill="#ffffff" stroke="#222222" stroke-width="1.1"/>
      <text x="253" y="28" font-size="10.2" font-weight="700" fill="#111111">2. Cut</text>
      <text x="253" y="44" font-size="8.4" fill="#555555">Slice core gap segment</text>

      <line x1="328" y1="32" x2="350" y2="32" stroke="#333333" stroke-width="1.1" marker-end="url(#arrow3)"/>

      <rect x="352" y="8" width="150" height="48" rx="3" fill="#ffffff" stroke="#222222" stroke-width="1.1"/>
      <text x="427" y="28" font-size="10.2" font-weight="700" fill="#111111">3. Build</text>
      <text x="427" y="44" font-size="8.4" fill="#555555">Pinned Docker + prompt</text>

      <line x1="502" y1="32" x2="524" y2="32" stroke="#333333" stroke-width="1.1" marker-end="url(#arrow3)"/>

      <rect x="526" y="8" width="150" height="48" rx="3" fill="#f3f3f3" stroke="#111111" stroke-width="1.4"/>
      <text x="601" y="28" font-size="10.2" font-weight="700" fill="#111111">4. Run &amp; Read</text>
      <text x="601" y="44" font-size="8.4" fill="#444444">Oracle + trajectory audit</text>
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
        return stash(f'<span class="math">{format_latex_fallback(expr)}</span>')

    text = re.sub(r"(?<!\\)\$(?!\d)([^$\n]+?)(?<!\s)\$", repl_math, text)

    # 3. Links [label](url)
    def repl_link(m: re.Match[str]) -> str:
        label = html.escape(m.group(1))
        url = html.escape(m.group(2))
        return stash(f'<a href="{url}">{label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # Handle escaped literal asterisks \* before bold/italic parsing
    text = text.replace(r"\*", "&#42;")

    # Escape remaining HTML
    text = html.escape(text)
    text = text.replace("&amp;#42;", "*")

    # 4. Bold and italic
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)

    # Restore tokens in reverse order so nested tokens (e.g. `code` inside [link](url)) expand cleanly
    for idx in range(len(tokens) - 1, -1, -1):
        text = text.replace(f"\x00TOK{idx}\x00", tokens[idx])
    return text


def md_to_html(
    md_text: str,
    is_preface: bool = False,
    is_ch1: bool = False,
    is_ch2: bool = False,
    is_ch10: bool = False,
) -> str:
    lines = md_text.strip().splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    inserted_diagram = False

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
            rendered = DISPLAY_MATH_MAP.get(expr, format_latex_fallback(expr))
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
                      <div class="cover-kicker">OPEN-SOURCE 14-CHAPTER MONOGRAPH · v1.0</div>
                      <div class="cover-title">Understanding AI Benchmarks</div>
                      <div class="cover-subtitle">Quantitative Analysis and Evaluation Design</div>
                      <div class="cover-meta">Koutian Wu &nbsp;·&nbsp; Companion code: <code>calculations/calc.py</code> &nbsp;·&nbsp; github.com/ktwu01/ai-benchmark-book</div>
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
            if is_ch1 and not inserted_diagram and "Measurement Stack" in heading:
                out.append(STACK_SVG)
                inserted_diagram = True
            elif is_ch2 and not inserted_diagram and "Compass vs. Certificate" in heading:
                out.append(VALIDITY_CHAIN_SVG)
                inserted_diagram = True
            elif is_ch10 and not inserted_diagram and "Find" in heading:
                out.append(AUTHORING_LOOP_SVG)
                inserted_diagram = True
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
                i += 1
                sub_blocks: list[str] = []
                while i < n and lines[i].startswith("  ") and lines[i].strip():
                    sub = lines[i].strip()
                    sub_blocks.append(f"<div class='list-cont'>{render_inline(sub)}</div>")
                    i += 1
                items.append(f"<li>{render_inline(item_text)}{''.join(sub_blocks)}</li>")
            out.append(f"<ol>{''.join(items)}</ol>")
            continue

        # Unordered list (supports indented $$ math or nested bullets inside list item)
        if stripped.startswith("- "):
            items = []
            while i < n and lines[i].strip().startswith("- ") and not lines[i].startswith("  "):
                item_text = lines[i].strip()[2:]
                i += 1
                sub_blocks = []
                while i < n and lines[i].startswith("  ") and lines[i].strip():
                    sub = lines[i].strip()
                    if sub.startswith("$$") and sub.endswith("$$"):
                        expr = sub[2:-2].strip()
                        sub_blocks.append(
                            f'<div class="math-block compact">{DISPLAY_MATH_MAP.get(expr, format_latex_fallback(expr))}</div>'
                        )
                    elif sub.startswith("- "):
                        sub_blocks.append(f"<div class='list-cont'>&bull; {render_inline(sub[2:])}</div>")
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
  margin: 0.58in 0.65in 0.58in 0.65in;
  @top-right {
    content: "Understanding AI Benchmarks";
    font-family: Georgia, "Times New Roman", serif;
    font-size: 7.6pt;
    font-style: italic;
    color: #555555;
  }
  @bottom-left {
    content: "github.com/ktwu01/ai-benchmark-book";
    font-family: Georgia, "Times New Roman", serif;
    font-size: 7.5pt;
    color: #555555;
  }
  @bottom-right {
    content: counter(page) " / " counter(pages);
    font-family: Georgia, "Times New Roman", serif;
    font-size: 7.8pt;
    color: #222222;
  }
}

@page :first {
  @top-right { content: normal; }
}

* { box-sizing: border-box; }

body {
  font-family: Georgia, "Charter", "Times New Roman", serif;
  font-size: 8.9pt;
  line-height: 1.41;
  color: #111111;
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
  background: #ffffff;
  color: #111111;
  padding: 6px 0 10px 0;
  border-top: 2px solid #111111;
  border-bottom: 1px solid #111111;
  margin-bottom: 11px;
}

.cover-kicker {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  font-size: 7.0pt;
  letter-spacing: 1.2px;
  text-transform: uppercase;
  color: #555555;
  font-weight: 600;
  margin-bottom: 3px;
}

.cover-title {
  font-size: 19pt;
  font-weight: 700;
  letter-spacing: -0.2px;
  line-height: 1.15;
  color: #111111;
}

.cover-subtitle {
  font-size: 10.4pt;
  font-style: italic;
  color: #333333;
  margin-top: 2px;
  font-weight: 400;
}

.cover-meta {
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  font-size: 7.6pt;
  color: #555555;
  margin-top: 6px;
}

.cover-meta code {
  background: #f3f3f3;
  color: #111111;
  padding: 1px 4px;
  border-radius: 2px;
}

h1 {
  font-size: 14.0pt;
  font-weight: 700;
  color: #111111;
  border-bottom: 1.2px solid #111111;
  padding-bottom: 4px;
  margin: 0 0 8px 0;
  line-height: 1.2;
}

h1.preface-h1 {
  font-size: 11.6pt;
  border-bottom: 0.75px solid #999999;
  margin-bottom: 6px;
}

h2 {
  font-size: 10.2pt;
  font-weight: 700;
  color: #111111;
  margin: 9px 0 4px 0;
  line-height: 1.25;
}

p {
  margin: 0 0 5.5px 0;
}

ul, ol {
  margin: 3px 0 6.5px 0;
  padding-left: 17px;
}

li {
  margin-bottom: 3px;
}

.list-cont {
  margin-top: 2px;
}

a {
  color: #111111;
  text-decoration: underline;
  text-decoration-color: #999999;
  text-underline-offset: 2px;
}

code {
  font-family: "SFMono-Regular", Menlo, Monaco, Consolas, monospace;
  font-size: 7.8pt;
  background: #f4f4f4;
  color: #111111;
  padding: 1px 3.5px;
  border-radius: 2px;
}

pre {
  background: #f7f7f7;
  color: #111111;
  border: 0.75px solid #cccccc;
  padding: 6px 9px;
  border-radius: 2px;
  margin: 5px 0 7px 0;
  overflow: hidden;
}

pre code {
  background: transparent;
  color: #111111;
  padding: 0;
  font-size: 8.0pt;
}

blockquote {
  margin: 6px 0;
  padding: 5px 10px;
  background: #fafafa;
  border-left: 2.2px solid #333333;
  color: #222222;
  font-size: 8.5pt;
}

.math-block {
  text-align: center;
  background: #ffffff;
  border-top: 0.5px solid #dddddd;
  border-bottom: 0.5px solid #dddddd;
  padding: 5px 8px;
  margin: 5px 0 6px 0;
  font-family: Georgia, "Times New Roman", serif;
  font-size: 9.8pt;
  color: #111111;
}

.math-block.compact {
  padding: 3.5px 6px;
  margin: 3.5px 0;
  font-size: 9.2pt;
}

.math {
  font-family: Georgia, "Times New Roman", serif;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin: 5.5px 0 7.5px 0;
  font-size: 7.8pt;
  line-height: 1.3;
  border-top: 1.3px solid #111111;
  border-bottom: 1.3px solid #111111;
}

thead tr {
  background: #f7f7f7;
  color: #111111;
  border-bottom: 0.8px solid #444444;
}

th {
  padding: 4px 5.5px;
  font-weight: 700;
  border: none;
}

th code {
  background: #eaeaea;
  color: #111111;
}

td {
  padding: 3.2px 5.5px;
  border: none;
  border-bottom: 0.4px solid #e2e2e2;
  vertical-align: top;
}

tbody tr:last-child td {
  border-bottom: none;
}

.diagram {
  margin: 4px 0 6px 0;
}
"""


def build() -> None:
    chapter_files = sorted(CHAPTERS_DIR.glob("*.md"))
    if len(chapter_files) != 14:
        raise RuntimeError(f"Expected 14 chapter files, found {len(chapter_files)}")

    sections: list[str] = []
    for idx, path in enumerate(chapter_files):
        text = path.read_text(encoding="utf-8")
        body = md_to_html(
            text,
            is_preface=(idx == 0),
            is_ch1=(idx == 1),
            is_ch2=(idx == 2),
            is_ch10=(idx == 10),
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

    # Verify >= 14 pages if pdfinfo is available
    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo:
        info = subprocess.check_output([pdfinfo, str(OUTPUT_PDF)], text=True)
        m = re.search(r"Pages:\s+(\d+)", info)
        if m:
            pages = int(m.group(1))
            print(f"Built {OUTPUT_PDF.name}: {pages} pages")
            if pages < 14:
                raise RuntimeError(f"Expected at least 14 pages, got {pages}")
            return
    print(f"Built {OUTPUT_PDF.name}")


if __name__ == "__main__":
    build()
