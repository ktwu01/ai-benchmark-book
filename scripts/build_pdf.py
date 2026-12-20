#!/usr/bin/env python3
"""Multi-language PDF monograph builder for ai-benchmark-book using WeasyPrint.

Zero third-party Python library imports required in this script (uses Python 3.10+
stdlib + the `weasyprint` CLI and optional `pdfinfo` CLI).

Supports:
  - `--lang en`, `--lang zh-CN`, `--lang all` (default: `all`, building every
    configured language in `i18n/languages.json` whose `chapters_dir` exists
    and contains Markdown chapters).
  - General recursive LaTeX-math-to-HTML converter (`\\frac`, `\\sqrt`, `\\binom`,
    `\\left` / `\\right`, `\\sum`, `\\prod`, `\\text`, `\\mathbf`, `\\mathrm`,
    accents, nested subscripts/superscripts, Greek letters, operators, environments)
    with a strict assertion that zero raw unrendered LaTeX commands (`\\[a-zA-Z]+`)
    remain in the generated HTML.
  - Automatic stripping of optional GitHub navigation bars (`<!-- book-nav-start -->`
    ... `<!-- book-nav-end -->` or top `← [` / `Language:` / `语言：` lines).
  - Localized vector SVG diagram injection by chapter filename prefix (`01-`, `02-`,
    `03-`, `10-`, `11-`) sourced from `i18n/languages.json`.
  - CJK-ready serif, sans-serif, and monospace font stacks.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = ROOT / "i18n" / "languages.json"

# ---------------------------------------------------------------------------
# LaTeX Symbol & Function Tables
# ---------------------------------------------------------------------------

GREEK_AND_SYMBOLS: dict[str, str] = {
    # Lowercase Greek
    "alpha": "&alpha;",
    "beta": "&beta;",
    "gamma": "&gamma;",
    "delta": "&delta;",
    "epsilon": "&epsilon;",
    "varepsilon": "&epsilon;",
    "zeta": "&zeta;",
    "eta": "&eta;",
    "theta": "&theta;",
    "vartheta": "&thetasym;",
    "iota": "&iota;",
    "kappa": "&kappa;",
    "varkappa": "&kappa;",
    "lambda": "&lambda;",
    "mu": "&mu;",
    "nu": "&nu;",
    "xi": "&xi;",
    "omicron": "&omicron;",
    "pi": "&pi;",
    "varpi": "&piv;",
    "rho": "&rho;",
    "varrho": "&rho;",
    "sigma": "&sigma;",
    "varsigma": "&sigmaf;",
    "tau": "&tau;",
    "upsilon": "&upsilon;",
    "phi": "&phi;",
    "varphi": "&#981;",
    "chi": "&chi;",
    "psi": "&psi;",
    "omega": "&omega;",
    # Uppercase Greek
    "Gamma": "&Gamma;",
    "Delta": "&Delta;",
    "Theta": "&Theta;",
    "Lambda": "&Lambda;",
    "Xi": "&Xi;",
    "Pi": "&Pi;",
    "Sigma": "&Sigma;",
    "Upsilon": "&Upsilon;",
    "Phi": "&Phi;",
    "Psi": "&Psi;",
    "Omega": "&Omega;",
    # Big operators
    "sum": '<span class="mbigop">&sum;</span>',
    "prod": '<span class="mbigop">&prod;</span>',
    "coprod": '<span class="mbigop">&#8720;</span>',
    "int": '<span class="mbigop">&int;</span>',
    "oint": '<span class="mbigop">&#8750;</span>',
    "bigcup": '<span class="mbigop">&#8899;</span>',
    "bigcap": '<span class="mbigop">&#8898;</span>',
    "bigoplus": '<span class="mbigop">&#10753;</span>',
    "bigotimes": '<span class="mbigop">&#10754;</span>',
    "bigsqcup": '<span class="mbigop">&#10758;</span>',
    "bigvee": '<span class="mbigop">&#8897;</span>',
    "bigwedge": '<span class="mbigop">&#8896;</span>',
    # Relations
    "le": "&le;",
    "leq": "&le;",
    "leqslant": "&le;",
    "ge": "&ge;",
    "geq": "&ge;",
    "geqslant": "&ge;",
    "neq": "&ne;",
    "ne": "&ne;",
    "approx": "&approx;",
    "sim": "&sim;",
    "simeq": "&#8771;",
    "cong": "&cong;",
    "equiv": "&equiv;",
    "propto": "&prop;",
    "ll": "&#8810;",
    "gg": "&#8811;",
    "prec": "&#8826;",
    "succ": "&#8827;",
    "preceq": "&#10927;",
    "succeq": "&#10928;",
    "asymp": "&#8781;",
    "doteq": "&#8784;",
    "triangleq": "&#8796;",
    "coloneqq": "&#8788;",
    "models": "&#8871;",
    "vdash": "&#8866;",
    # Arrows
    "to": "&rarr;",
    "rightarrow": "&rarr;",
    "leftarrow": "&larr;",
    "gets": "&larr;",
    "leftrightarrow": "&harr;",
    "longrightarrow": "&#10230;",
    "longleftarrow": "&#10229;",
    "longleftrightarrow": "&#10231;",
    "Rightarrow": "&rArr;",
    "implies": "&rArr;",
    "Leftarrow": "&lArr;",
    "impliedby": "&lArr;",
    "Leftrightarrow": "&hArr;",
    "iff": "&hArr;",
    "Longleftrightarrow": "&#10234;",
    "Longrightarrow": "&#10233;",
    "Longleftarrow": "&#10232;",
    "mapsto": "&#8614;",
    "longmapsto": "&#10236;",
    "uparrow": "&uarr;",
    "downarrow": "&darr;",
    "Uparrow": "&uArr;",
    "Downarrow": "&dArr;",
    "nearrow": "&#8599;",
    "searrow": "&#8600;",
    # Binary operators
    "times": "&times;",
    "cdot": "&middot;",
    "cdots": "&#8943;",
    "ldots": "&hellip;",
    "dots": "&hellip;",
    "vdots": "&#8942;",
    "ddots": "&#8945;",
    "pm": "&plusmn;",
    "mp": "&#8723;",
    "div": "&divide;",
    "ast": "&lowast;",
    "star": "&#8902;",
    "circ": "&#8728;",
    "bullet": "&bull;",
    "oplus": "&oplus;",
    "otimes": "&otimes;",
    "ominus": "&#8854;",
    "odot": "&#8857;",
    "setminus": "&#8726;",
    "cup": "&cup;",
    "cap": "&cap;",
    "sqcup": "&#8852;",
    "sqcap": "&#8851;",
    "vee": "&or;",
    "lor": "&or;",
    "wedge": "&and;",
    "land": "&and;",
    # Set / logic / misc
    "in": "&isin;",
    "notin": "&notin;",
    "ni": "&ni;",
    "subset": "&sub;",
    "subseteq": "&sube;",
    "supset": "&sup;",
    "supseteq": "&supe;",
    "subsetneq": "&#8842;",
    "supsetneq": "&#8843;",
    "emptyset": "&empty;",
    "varnothing": "&empty;",
    "forall": "&forall;",
    "exists": "&exist;",
    "nexists": "&#8708;",
    "neg": "&not;",
    "lnot": "&not;",
    "mid": "&#8739;",
    "nmid": "&#8740;",
    "parallel": "&#8741;",
    "perp": "&perp;",
    "top": "&#8868;",
    "bot": "&perp;",
    "infty": "&infin;",
    "partial": "&part;",
    "nabla": "&nabla;",
    "ell": "&#8467;",
    "hbar": "&#8463;",
    "Re": "&real;",
    "Im": "&image;",
    "wp": "&weierp;",
    "aleph": "&alefsym;",
    "angle": "&ang;",
    "triangle": "&#9651;",
    "Box": "&#9633;",
    "square": "&#9633;",
    "checkmark": "&#10003;",
    "dagger": "&dagger;",
    "ddagger": "&Dagger;",
    "prime": "&prime;",
    "backslash": "&#92;",
    "degree": "&deg;",
    # Delimiters
    "lceil": "&lceil;",
    "rceil": "&rceil;",
    "lfloor": "&lfloor;",
    "rfloor": "&rfloor;",
    "langle": "&lang;",
    "rangle": "&rang;",
    "vert": "|",
    "Vert": "&#8214;",
    "lbrace": "{",
    "rbrace": "}",
}

NAMED_OPERATORS: set[str] = {
    "ln",
    "log",
    "lg",
    "exp",
    "sin",
    "cos",
    "tan",
    "cot",
    "sec",
    "csc",
    "arcsin",
    "arccos",
    "arctan",
    "sinh",
    "cosh",
    "tanh",
    "min",
    "max",
    "sup",
    "inf",
    "lim",
    "limsup",
    "liminf",
    "arg",
    "argmax",
    "argmin",
    "det",
    "dim",
    "ker",
    "hom",
    "deg",
    "gcd",
    "lcm",
    "Pr",
    "Var",
    "Cov",
    "Corr",
    "Bias",
    "MSE",
    "SE",
    "CI",
    "tr",
    "rank",
    "diag",
    "sign",
    "sgn",
    "erf",
    "erfc",
    "bmod",
    "mod",
}

BLACKBOARD_MAP: dict[str, str] = {
    "R": "&#8477;",
    "N": "&#8469;",
    "Z": "&#8484;",
    "Q": "&#8474;",
    "C": "&#8450;",
    "E": "&#120124;",
    "P": "&#8473;",
    "I": "&#120128;",
    "1": "&#120793;",
}

DELIMITER_SIZING_CMDS: set[str] = {
    "big",
    "Big",
    "bigg",
    "Bigg",
    "bigl",
    "bigr",
    "bigm",
    "Bigl",
    "Bigr",
    "Bigm",
    "biggl",
    "biggr",
    "biggm",
    "Biggl",
    "Biggr",
    "Biggm",
    "middle",
}

ESCAPED_PUNCT: dict[str, str] = {
    "%": "%",
    "$": "$",
    "&": "&amp;",
    "#": "#",
    "_": "_",
    "{": "{",
    "}": "}",
    "|": "&#8214;",
    ",": "&#8239;",
    ";": "&nbsp;",
    ":": "&nbsp;",
    " ": "&nbsp;",
    "!": "",
}


# ---------------------------------------------------------------------------
# Recursive LaTeX-Math-to-HTML Parser
# ---------------------------------------------------------------------------


def _escape_latex_text_arg(raw: str, display: bool = False) -> str:
    """Render the interior of \\text{...} / \\mbox{...}, handling nested $...$ and escapes."""
    out: list[str] = []
    i = 0
    n = len(raw)
    while i < n:
        ch = raw[i]
        if ch == "\\" and i + 1 < n:
            nxt = raw[i + 1]
            if nxt in ESCAPED_PUNCT:
                out.append(ESCAPED_PUNCT[nxt])
                i += 2
                continue
            if nxt == " ":
                out.append("&nbsp;")
                i += 2
                continue
            # Check named symbol inside \text{...} such as \text{--} or \textbf{...}
            m = re.match(r"\\([a-zA-Z]+)", raw[i:])
            if m:
                cmd = m.group(1)
                if cmd in GREEK_AND_SYMBOLS:
                    out.append(GREEK_AND_SYMBOLS[cmd])
                    i += len(m.group(0))
                    continue
        if ch == "$":
            end = raw.find("$", i + 1)
            if end != -1:
                out.append(latex_to_html(raw[i + 1 : end], display=display))
                i = end + 1
                continue
        if ch == "~":
            out.append("&nbsp;")
            i += 1
            continue
        out.append(html.escape(ch))
        i += 1
    return "".join(out)


class _LatexParser:
    """Recursive-descent LaTeX math expression converter producing clean HTML."""

    def __init__(self, src: str, display: bool = False, italic_vars: bool = True) -> None:
        self.src = src
        self.n = len(src)
        self.pos = 0
        self.display = display
        self.italic_vars = italic_vars

    def _peek(self) -> str:
        return self.src[self.pos] if self.pos < self.n else ""

    def _skip_ws(self) -> None:
        while self.pos < self.n and self.src[self.pos].isspace():
            self.pos += 1

    def _read_balanced(self, open_ch: str, close_ch: str) -> str:
        assert self.src[self.pos] == open_ch
        self.pos += 1
        start = self.pos
        depth = 1
        while self.pos < self.n and depth > 0:
            ch = self.src[self.pos]
            if ch == "\\":
                self.pos += 2
                continue
            if ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0:
                    inner = self.src[start : self.pos]
                    self.pos += 1
                    return inner
            self.pos += 1
        return self.src[start : self.pos]

    def _read_optional_bracket(self) -> str | None:
        save = self.pos
        self._skip_ws()
        if self._peek() == "[":
            return self._read_balanced("[", "]")
        self.pos = save
        return None

    def _read_arg_raw(self) -> str:
        self._skip_ws()
        if self.pos >= self.n:
            return ""
        ch = self.src[self.pos]
        if ch == "{":
            return self._read_balanced("{", "}")
        if ch == "\\":
            start = self.pos
            self.pos += 1
            if self.pos < self.n and self.src[self.pos].isalpha():
                while self.pos < self.n and self.src[self.pos].isalpha():
                    self.pos += 1
            elif self.pos < self.n:
                self.pos += 1
            return self.src[start : self.pos]
        self.pos += 1
        return ch

    def _read_delimiter_token(self) -> str:
        self._skip_ws()
        if self.pos >= self.n:
            return ""
        ch = self.src[self.pos]
        if ch == ".":
            self.pos += 1
            return ""
        if ch in "()[]|/":
            self.pos += 1
            return html.escape(ch)
        if ch == "\\":
            self.pos += 1
            if self.pos >= self.n:
                return ""
            if not self.src[self.pos].isalpha():
                esc = self.src[self.pos]
                self.pos += 1
                if esc in ("{", "}"):
                    return esc
                if esc == "|":
                    return "&#8214;"
                return html.escape(esc)
            start = self.pos
            while self.pos < self.n and self.src[self.pos].isalpha():
                self.pos += 1
            cmd = self.src[start : self.pos]
            return GREEK_AND_SYMBOLS.get(cmd, f"\\{cmd}")
        self.pos += 1
        return html.escape(ch)

    def _render_sub(self, sub_src: str, italic_vars: bool | None = None) -> str:
        iv = self.italic_vars if italic_vars is None else italic_vars
        return _LatexParser(sub_src, display=self.display, italic_vars=iv).parse()

    def _render_accent(self, arg_raw: str, combining_entity: str, fallback_mark: str, overline: bool = False) -> str:
        arg_clean = arg_raw.strip()
        rendered = self._render_sub(arg_clean)
        if overline and len(arg_clean) > 1:
            return f'<span class="moverline">{rendered}</span>'
        # Single plain ASCII letter
        if len(arg_clean) == 1 and arg_clean.isalpha():
            if self.italic_vars:
                return f"<i>{html.escape(arg_clean)}{combining_entity}</i>"
            return f"{html.escape(arg_clean)}{combining_entity}"
        # Single Greek symbol like \theta or \rho
        if arg_clean.startswith("\\") and arg_clean[1:] in GREEK_AND_SYMBOLS:
            sym = GREEK_AND_SYMBOLS[arg_clean[1:]]
            return f"{sym}{combining_entity}"
        return (
            f'<span class="maccent">'
            f'<span class="maccent-mark">{fallback_mark}</span>'
            f'<span class="maccent-base">{rendered}</span>'
            f"</span>"
        )

    def _parse_environment(self, env_name: str) -> str:
        end_tag = f"\\end{{{env_name}}}"
        idx = self.src.find(end_tag, self.pos)
        if idx == -1:
            body = self.src[self.pos :]
            self.pos = self.n
        else:
            body = self.src[self.pos : idx]
            self.pos = idx + len(end_tag)

        # Strip optional column alignment spec on array, e.g. {cc}
        body_stripped = body.lstrip()
        if env_name == "array" and body_stripped.startswith("{"):
            tmp = _LatexParser(body_stripped, display=self.display)
            tmp._read_balanced("{", "}")
            body = body_stripped[tmp.pos :]

        # Split rows on \\ (outside nested braces)
        rows = self._split_top_level(body, r"\\")
        rendered_rows: list[str] = []
        for r in rows:
            if not r.strip():
                continue
            cells = self._split_top_level(r, "&")
            tds = "".join(
                f'<span class="menv-cell">{self._render_sub(c.strip())}</span>' for c in cells
            )
            rendered_rows.append(f'<span class="menv-row">{tds}</span>')

        inner_html = "".join(rendered_rows)
        if env_name == "cases":
            return f'<span class="mcases"><span class="mdelim">{{</span><span class="menv-grid">{inner_html}</span></span>'
        if env_name == "pmatrix":
            return f'<span class="mmatrix">(<span class="menv-grid">{inner_html}</span>)</span>'
        if env_name == "bmatrix":
            return f'<span class="mmatrix">[<span class="menv-grid">{inner_html}</span>]</span>'
        if env_name == "vmatrix":
            return f'<span class="mmatrix">|<span class="menv-grid">{inner_html}</span>|</span>'
        return f'<span class="menv-grid">{inner_html}</span>'

    @staticmethod
    def _split_top_level(s: str, sep: str) -> list[str]:
        parts: list[str] = []
        cur: list[str] = []
        depth = 0
        i = 0
        n = len(s)
        sep_len = len(sep)
        while i < n:
            if depth == 0 and s[i : i + sep_len] == sep:
                parts.append("".join(cur))
                cur = []
                i += sep_len
                continue
            ch = s[i]
            if ch == "\\" and i + 1 < n and sep != r"\\":
                cur.append(s[i : i + 2])
                i += 2
                continue
            if ch == "{":
                depth += 1
            elif ch == "}" and depth > 0:
                depth -= 1
            cur.append(ch)
            i += 1
        parts.append("".join(cur))
        return parts

    def _parse_command(self) -> str:
        assert self.src[self.pos] == "\\"
        self.pos += 1
        if self.pos >= self.n:
            return ""
        ch = self.src[self.pos]

        # Non-alpha single-character commands: \%, \$, \&, \#, \_, \{, \}, \,, \;, \:, \!, \\, \
        if not ch.isalpha():
            self.pos += 1
            if ch == "\\":
                return "<br>"
            if ch in ESCAPED_PUNCT:
                return ESCAPED_PUNCT[ch]
            return html.escape(ch)

        start = self.pos
        while self.pos < self.n and self.src[self.pos].isalpha():
            self.pos += 1
        cmd = self.src[start : self.pos]

        # Starred variants like \operatorname*
        if self._peek() == "*" and cmd in ("operatorname",):
            self.pos += 1

        # 1. Spacing commands
        if cmd == "quad":
            return "&emsp;"
        if cmd == "qquad":
            return "&emsp;&emsp;"
        if cmd in ("enspace", "thinspace"):
            return "&nbsp;"
        if cmd in ("displaystyle", "textstyle", "scriptstyle", "scriptscriptstyle", "limits", "nolimits", "nonumber"):
            return ""

        # 2. Delimiters (\left, \right, \big, \Big, ...)
        if cmd in ("left", "right") or cmd in DELIMITER_SIZING_CMDS:
            delim = self._read_delimiter_token()
            return f'<span class="mdelim">{delim}</span>' if delim else ""

        # 3. Environments
        if cmd == "begin":
            env_name = self._read_arg_raw().strip()
            return self._parse_environment(env_name)

        # 4. Fractions & binomials
        if cmd in ("frac", "dfrac", "tfrac", "cfrac"):
            num = self._render_sub(self._read_arg_raw())
            den = self._render_sub(self._read_arg_raw())
            cls = "mfrac" if (self.display or cmd == "dfrac") else "mfrac inline"
            return f'<span class="{cls}"><span class="mnum">{num}</span><span class="mden">{den}</span></span>'

        if cmd in ("binom", "dbinom", "tbinom"):
            top = self._render_sub(self._read_arg_raw())
            bot = self._render_sub(self._read_arg_raw())
            cls = "mbinom" if (self.display or cmd == "dbinom") else "mbinom inline"
            return (
                f'<span class="{cls}">'
                f'<span class="mdelim">(</span>'
                f'<span class="mbinom-stack"><span class="mbinom-top">{top}</span><span class="mbinom-bot">{bot}</span></span>'
                f'<span class="mdelim">)</span>'
                f"</span>"
            )

        # 5. Roots
        if cmd == "sqrt":
            deg = self._read_optional_bracket()
            rad = self._render_sub(self._read_arg_raw())
            deg_html = f'<sup class="mroot-deg">{self._render_sub(deg)}</sup>' if deg else ""
            return f'{deg_html}<span class="mrad">&radic;</span><span class="msqrt">{rad}</span>'

        # 6. Text & font switches
        if cmd in ("text", "textrm", "textup", "mbox", "hbox"):
            raw = self._read_arg_raw()
            return f'<span class="mtext">{_escape_latex_text_arg(raw, display=self.display)}</span>'
        if cmd == "textbf":
            raw = self._read_arg_raw()
            return f'<strong class="mtext">{_escape_latex_text_arg(raw, display=self.display)}</strong>'
        if cmd in ("textit", "emph"):
            raw = self._read_arg_raw()
            return f'<em class="mtext">{_escape_latex_text_arg(raw, display=self.display)}</em>'
        if cmd == "texttt":
            raw = self._read_arg_raw()
            return f"<code>{html.escape(raw)}</code>"
        if cmd in ("mathrm", "operatorname"):
            raw = self._read_arg_raw()
            return f'<span class="mrm">{self._render_sub(raw, italic_vars=False)}</span>'
        if cmd in ("mathbf", "boldsymbol", "bm"):
            raw = self._read_arg_raw()
            return f'<strong class="mbf">{self._render_sub(raw, italic_vars=False)}</strong>'
        if cmd == "mathit":
            raw = self._read_arg_raw()
            return f"<i>{self._render_sub(raw, italic_vars=True)}</i>"
        if cmd == "mathcal":
            raw = self._read_arg_raw()
            return f'<span class="mcal">{self._render_sub(raw, italic_vars=True)}</span>'
        if cmd == "mathsf":
            raw = self._read_arg_raw()
            return f'<span class="msf">{self._render_sub(raw, italic_vars=False)}</span>'
        if cmd == "mathtt":
            raw = self._read_arg_raw()
            return f"<code>{self._render_sub(raw, italic_vars=False)}</code>"
        if cmd == "mathbb":
            raw = self._read_arg_raw().strip()
            if raw in BLACKBOARD_MAP:
                return f'<span class="mbb">{BLACKBOARD_MAP[raw]}</span>'
            return f'<strong class="mbb">{self._render_sub(raw, italic_vars=False)}</strong>'

        # 7. Accents & decorations
        if cmd in ("hat", "widehat"):
            return self._render_accent(self._read_arg_raw(), "&#770;", "^")
        if cmd in ("bar", "overline"):
            return self._render_accent(self._read_arg_raw(), "&#772;", "&macr;", overline=True)
        if cmd in ("tilde", "widetilde"):
            return self._render_accent(self._read_arg_raw(), "&#771;", "~")
        if cmd in ("vec", "overrightarrow"):
            return self._render_accent(self._read_arg_raw(), "&#8407;", "&rarr;")
        if cmd == "dot":
            return self._render_accent(self._read_arg_raw(), "&#775;", "&middot;")
        if cmd == "ddot":
            return self._render_accent(self._read_arg_raw(), "&#776;", "&uml;")
        if cmd == "underline":
            return f'<span class="munderline">{self._render_sub(self._read_arg_raw())}</span>'
        if cmd in ("overbrace", "underbrace"):
            return self._render_sub(self._read_arg_raw())
        if cmd == "pmod":
            return f'&nbsp;(<span class="mop">mod</span>&nbsp;{self._render_sub(self._read_arg_raw())})'
        if cmd in ("stackrel", "overset"):
            top = self._render_sub(self._read_arg_raw())
            base = self._render_sub(self._read_arg_raw())
            return f'<span class="maccent"><span class="maccent-mark">{top}</span><span class="maccent-base">{base}</span></span>'
        if cmd == "underset":
            bot = self._render_sub(self._read_arg_raw())
            base = self._render_sub(self._read_arg_raw())
            return f"{base}<sub>{bot}</sub>"

        # 8. Named upright math functions
        if cmd in NAMED_OPERATORS:
            label = "arg&thinsp;max" if cmd == "argmax" else ("arg&thinsp;min" if cmd == "argmin" else cmd)
            return f'<span class="mop">{label}</span>'

        # 9. Greek letters & standard symbols
        if cmd in GREEK_AND_SYMBOLS:
            return GREEK_AND_SYMBOLS[cmd]

        # Unknown command: preserve \cmd verbatim so assert_no_unrendered_latex catches it loudly!
        return f"\\{cmd}"

    def _parse_atom(self) -> str:
        ch = self._peek()
        if not ch:
            return ""
        if ch == "{":
            inner = self._read_balanced("{", "}")
            return self._render_sub(inner)
        if ch == "\\":
            return self._parse_command()
        self.pos += 1
        if ch.isalpha():
            return f"<i>{ch}</i>" if self.italic_vars else ch
        if ch == "-":
            return " &minus; " if self._has_binary_context() else "&minus;"
        if ch == "+":
            return " + " if self._has_binary_context() else "+"
        if ch == "=":
            return " = "
        if ch == "~":
            return "&nbsp;"
        return html.escape(ch)

    def _has_binary_context(self) -> bool:
        # Lightweight spacing check: add thin visual breathing room in display equations
        return False

    def parse(self) -> str:
        parts: list[str] = []
        while self.pos < self.n:
            ch = self.src[self.pos]
            if ch.isspace():
                self.pos += 1
                if parts and not parts[-1].endswith((" ", "&nbsp;", "&emsp;")):
                    parts.append(" ")
                continue

            # Standalone _ or ^ with empty base
            if ch in ("_", "^"):
                atom = ""
            else:
                atom = self._parse_atom()

            # Collect trailing primes, subscripts, and superscripts
            sub_html: str | None = None
            sup_html: str | None = None
            primes: list[str] = []

            while self.pos < self.n:
                save = self.pos
                self._skip_ws()
                nxt = self._peek()
                if nxt == "'":
                    cnt = 0
                    while self._peek() == "'":
                        self.pos += 1
                        cnt += 1
                    primes.append("&Prime;" if cnt == 2 else "&prime;" * cnt)
                    continue
                if nxt == "_":
                    self.pos += 1
                    raw_sub = self._read_arg_raw()
                    rendered_sub = self._render_sub(raw_sub)
                    sub_html = f"{sub_html},{rendered_sub}" if sub_html else rendered_sub
                    continue
                if nxt == "^":
                    self.pos += 1
                    raw_sup = self._read_arg_raw()
                    rendered_sup = self._render_sub(raw_sup)
                    sup_html = f"{sup_html}{rendered_sup}" if sup_html else rendered_sup
                    continue
                self.pos = save
                break

            piece = atom + "".join(primes)
            if sub_html is not None and sup_html is not None:
                piece += f"<sub>{sub_html}</sub><sup>{sup_html}</sup>"
            elif sub_html is not None:
                piece += f"<sub>{sub_html}</sub>"
            elif sup_html is not None:
                piece += f"<sup>{sup_html}</sup>"
            parts.append(piece)

        rendered = "".join(parts)
        rendered = re.sub(r" {2,}", " ", rendered).strip()
        return rendered


def latex_to_html(expr: str, display: bool = False) -> str:
    """Convert a LaTeX math expression into typographic HTML."""
    return _LatexParser(expr.strip(), display=display).parse()


def assert_no_unrendered_latex(html_doc: str, context: str = "generated HTML") -> None:
    """Assert zero raw unrendered LaTeX commands (\\[a-zA-Z]+) remain in generated HTML.

    Literal `<pre><code>...</code></pre>`, `<code>...</code>`, and `<style>...</style>`
    regions are excluded so code snippets containing escape sequences (e.g. `\\n`) are
    preserved while any unrendered LaTeX macro in math or prose raises ValueError.
    """
    scrubbed = re.sub(r"<style\b[^>]*>.*?</style>", "", html_doc, flags=re.DOTALL)
    scrubbed = re.sub(r"<pre\b[^>]*>.*?</pre>", "", scrubbed, flags=re.DOTALL)
    scrubbed = re.sub(r"<code\b[^>]*>.*?</code>", "", scrubbed, flags=re.DOTALL)
    leaked = sorted(set(re.findall(r"\\[a-zA-Z]+", scrubbed)))
    if leaked:
        raise ValueError(
            f"Unrendered LaTeX command(s) remained in {context}: {', '.join(leaked)}"
        )


# ---------------------------------------------------------------------------
# Inline Math vs. Currency Scanner & Markdown Stripper
# ---------------------------------------------------------------------------

_CURRENCY_START_RE = re.compile(
    r"^\d[\d,]*(?:\.\d+)?(?:\s*(?:[KMBTkmbt]\b|\+|%|/(?:task|item|yr|mo|hr|run|turn)|–|—|-|\s|,|，|。|；|：|\)|\]|$))"
)
_PROSE_WORD_RE = re.compile(r"(?<![\\a-zA-Z])[a-zA-Z]{4,}(?![a-zA-Z])")
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def _looks_like_currency_span(candidate: str, after_close_char: str) -> bool:
    """Return True if `$candidate$` is actually two currency signs rather than LaTeX math."""
    if not candidate or candidate[0].isspace() or candidate[-1].isspace():
        return True
    # In TeX/Pandoc/MathJax, a closing $ followed immediately by a digit (e.g. $105–$234) is currency.
    if after_close_char.isdigit():
        return True
    if _CURRENCY_START_RE.match(candidate):
        # Strip \text{...} before checking for prose/CJK between two currency $ signs
        without_text = re.sub(r"\\(?:text|textrm|textbf|textit|mbox)\{[^{}]*\}", "", candidate)
        if _CJK_RE.search(without_text) or _PROSE_WORD_RE.search(without_text):
            return True
        if any(sep in without_text for sep in ("–", "—", "/task", "/item", "/yr")):
            return True
    return False


def replace_inline_math(text: str, render_fn) -> str:
    """Scan `text` and replace inline `$...$` math spans using `render_fn(expr)`, skipping currency."""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n and text[i + 1] == "$":
            out.append("$")
            i += 2
            continue
        if ch == "$":
            # Do not treat $$ as inline math here
            if i + 1 < n and text[i + 1] == "$":
                out.append("$$")
                i += 2
                continue
            # If opening $ is followed by whitespace, it cannot open inline math
            if i + 1 >= n or text[i + 1].isspace():
                out.append("$")
                i += 1
                continue
            # If opening $ looks like standalone currency with no valid math close on this line
            matched = False
            search_from = i + 1
            while True:
                close = text.find("$", search_from)
                if close == -1 or "\n" in text[i + 1 : close]:
                    break
                if text[close - 1] == "\\":
                    search_from = close + 1
                    continue
                candidate = text[i + 1 : close]
                after_ch = text[close + 1] if close + 1 < n else ""
                if _looks_like_currency_span(candidate, after_ch):
                    # Opening $ was currency (e.g. `$200/task ... $2/task` or `$20B ... $\rho=0.5$`)
                    break
                out.append(render_fn(candidate))
                i = close + 1
                matched = True
                break
            if not matched:
                out.append("$")
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def strip_github_nav(md_text: str) -> str:
    """Strip optional GitHub navigation bars from chapter Markdown so PDFs & MkDocs stay pure."""
    # 1. Remove explicit <!-- book-nav-start --> ... <!-- book-nav-end --> blocks (and adjacent ---)
    cleaned = re.sub(
        r"<!--\s*book-nav-start\s*-->.*?<!--\s*book-nav-end\s*-->\s*(?:---\s*\n)?",
        "",
        md_text,
        flags=re.DOTALL,
    )
    lines = cleaned.splitlines()
    # 2. Strip top-of-file single-line GitHub navigation bars (before or immediately after H1)
    nav_markers = ("← [", "Language:", "语言：", "🌐 [")
    out: list[str] = []
    non_empty_seen = 0
    skip_next_hr = False
    for line in lines:
        s = line.strip()
        if skip_next_hr and s in ("---", "***", "___"):
            skip_next_hr = False
            continue
        if skip_next_hr and not s:
            continue
        skip_next_hr = False

        if non_empty_seen < 3 and s and not s.startswith("#") and any(m in s for m in nav_markers):
            skip_next_hr = True
            continue
        if s:
            non_empty_seen += 1
        out.append(line)
    return "\n".join(out).strip() + "\n"


# ---------------------------------------------------------------------------
# Localized Vector SVG Diagrams (Keyed by Chapter Filename Prefix)
# ---------------------------------------------------------------------------


def _svg_horizontal_pipeline(steps: list[dict[str, str]], aria_label: str, marker_id: str, feedback_loop: bool = False) -> str:
    """Render a crisp 4-step or 5-step localized vector pipeline SVG."""
    count = len(steps)
    height = 76 if feedback_loop else (70 if count == 5 else 66)
    display_h = 68 if feedback_loop else (62 if count == 5 else 58)

    if count == 5:
        box_w, gap, start_x, y_top, box_h = 118, 20, 4, 9, 50
    else:
        box_w, gap, start_x, y_top, box_h = 150, 24, 4, 8, 48

    parts: list[str] = [
        '<div class="diagram">',
        f'  <svg viewBox="0 0 680 {height}" width="100%" height="{display_h}" '
        f'role="img" aria-label="{html.escape(aria_label)}" xmlns="http://www.w3.org/2000/svg">',
        "    <defs>",
        f'      <marker id="{marker_id}" viewBox="0 0 10 10" refX="8" refY="5" '
        'markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">',
        '        <path class="svg-arrow-head" d="M 0 1 L 10 5 L 0 9 z" fill="#333333"/>',
        "      </marker>",
        "    </defs>",
        '    <g font-family="Georgia, \'Noto Serif CJK SC\', \'Source Han Serif SC\', \'Times New Roman\', serif" text-anchor="middle">',
    ]

    centers: list[float] = []
    mid_y = y_top + box_h / 2
    for idx, step in enumerate(steps):
        is_last = idx == count - 1
        x = start_x + idx * (box_w + gap)
        w = (676 - x) if is_last else box_w
        cx = x + w / 2
        centers.append(cx)
        fill = "#f3f3f3" if is_last else "#ffffff"
        stroke = "#111111" if is_last else "#222222"
        sw = "1.4" if is_last else "1.1"
        box_cls = "svg-box svg-box-accent" if is_last else "svg-box"
        sub_fill = "#444444" if is_last else "#555555"

        parts.append(
            f'      <rect class="{box_cls}" x="{x}" y="{y_top}" width="{w}" height="{box_h}" '
            f'rx="3" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        parts.append(
            f'      <text class="svg-title" x="{cx:.1f}" y="{y_top + 20}" '
            f'font-size="9.8" font-weight="700" fill="#111111">{html.escape(step["title"])}</text>'
        )
        parts.append(
            f'      <text class="svg-sub" x="{cx:.1f}" y="{y_top + 36}" '
            f'font-size="8.2" fill="{sub_fill}">{html.escape(step["subtitle"])}</text>'
        )
        if not is_last:
            x1 = x + w
            x2 = x + w + gap - 2
            parts.append(
                f'      <line class="svg-line" x1="{x1}" y1="{mid_y:.0f}" x2="{x2}" y2="{mid_y:.0f}" '
                f'stroke="#333333" stroke-width="1.1" marker-end="url(#{marker_id})"/>'
            )

    if feedback_loop and len(centers) >= 2:
        y_bot = y_top + box_h
        y_arc = y_bot + 13
        c_first = centers[0]
        c_last = centers[-1]
        parts.append(
            f'      <path class="svg-feedback" d="M {c_last:.1f} {y_bot} L {c_last:.1f} {y_arc} '
            f'L {c_first:.1f} {y_arc} L {c_first:.1f} {y_bot + 2}" '
            f'fill="none" stroke="#555555" stroke-width="0.95" stroke-dasharray="3.5,2.5" '
            f'marker-end="url(#{marker_id})"/>'
        )

    parts.extend(["    </g>", "  </svg>", "</div>"])
    return "\n".join(parts)


def _svg_bfe_ladder(steps: list[dict[str, str]], aria_label: str, marker_id: str) -> str:
    """Render the 2x2 progressive 4-Band BFE (L0-L12) capability ladder SVG."""
    coords = [
        (4, 6, 318, 42, False),
        (358, 6, 318, 42, False),
        (4, 58, 318, 42, False),
        (358, 58, 318, 42, True),
    ]
    parts: list[str] = [
        '<div class="diagram">',
        f'  <svg viewBox="0 0 680 106" width="100%" height="94" '
        f'role="img" aria-label="{html.escape(aria_label)}" xmlns="http://www.w3.org/2000/svg">',
        "    <defs>",
        f'      <marker id="{marker_id}" viewBox="0 0 10 10" refX="8" refY="5" '
        'markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">',
        '        <path class="svg-arrow-head" d="M 0 1 L 10 5 L 0 9 z" fill="#333333"/>',
        "      </marker>",
        "    </defs>",
        '    <g font-family="Georgia, \'Noto Serif CJK SC\', \'Source Han Serif SC\', \'Times New Roman\', serif" text-anchor="middle">',
    ]

    for idx, step in enumerate(steps[:4]):
        x, y, w, h, accent = coords[idx]
        cx = x + w / 2
        fill = "#f3f3f3" if accent else "#ffffff"
        stroke = "#111111" if accent else "#222222"
        sw = "1.4" if accent else "1.1"
        box_cls = "svg-box svg-box-accent" if accent else "svg-box"
        sub_fill = "#444444" if accent else "#555555"
        parts.append(
            f'      <rect class="{box_cls}" x="{x}" y="{y}" width="{w}" height="{h}" '
            f'rx="3" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        parts.append(
            f'      <text class="svg-title" x="{cx:.1f}" y="{y + 17}" '
            f'font-size="9.6" font-weight="700" fill="#111111">{html.escape(step["title"])}</text>'
        )
        parts.append(
            f'      <text class="svg-sub" x="{cx:.1f}" y="{y + 33}" '
            f'font-size="8.1" fill="{sub_fill}">{html.escape(step["subtitle"])}</text>'
        )

    # Row 1 arrow (Band 1 -> Band 2)
    parts.append(
        f'      <line class="svg-line" x1="322" y1="27" x2="355" y2="27" '
        f'stroke="#333333" stroke-width="1.1" marker-end="url(#{marker_id})"/>'
    )
    # Step connector from Band 2 down-left to Band 3
    parts.append(
        f'      <path class="svg-feedback" d="M 517 48 L 517 53 L 163 53 L 163 56" '
        f'fill="none" stroke="#444444" stroke-width="1.0" stroke-dasharray="3,2" '
        f'marker-end="url(#{marker_id})"/>'
    )
    # Row 2 arrow (Band 3 -> Band 4)
    parts.append(
        f'      <line class="svg-line" x1="322" y1="79" x2="355" y2="79" '
        f'stroke="#333333" stroke-width="1.1" marker-end="url(#{marker_id})"/>'
    )
    parts.extend(["    </g>", "  </svg>", "</div>"])
    return "\n".join(parts)


def render_chapter_svg(chapter_filename: str, lang_cfg: dict[str, Any], fallback_cfg: dict[str, Any] | None = None) -> str | None:
    """Return localized inline vector SVG HTML if `chapter_filename` matches a diagram prefix."""
    prefix = chapter_filename.split("-", 1)[0]
    if prefix not in ("01", "02", "03", "10", "11"):
        return None
    diagrams = lang_cfg.get("diagrams", {})
    spec = diagrams.get(prefix)
    if not spec and fallback_cfg:
        spec = fallback_cfg.get("diagrams", {}).get(prefix)
    if not spec:
        return None

    lang_slug = re.sub(r"[^a-zA-Z0-9]", "", lang_cfg.get("code", "en"))
    marker_id = f"arrow-{lang_slug}-{prefix}"
    steps = spec["steps"]
    aria = spec.get("aria_label", f"Chapter {prefix} diagram")

    if prefix == "03":
        return _svg_bfe_ladder(steps, aria, marker_id)
    if prefix in ("10", "11"):
        return _svg_horizontal_pipeline(steps, aria, marker_id, feedback_loop=True)
    return _svg_horizontal_pipeline(steps, aria, marker_id, feedback_loop=False)


# ---------------------------------------------------------------------------
# Markdown -> HTML Renderer
# ---------------------------------------------------------------------------


def _split_md_table_row(line: str) -> list[str]:
    """Split a Markdown table row on unescaped `|` outside backticks and `$...$` math."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]

    cells: list[str] = []
    cur: list[str] = []
    in_code = False
    in_math = False
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "\\" and i + 1 < n and s[i + 1] in ("|", "`", "$"):
            if s[i + 1] == "|":
                cur.append("|")
            else:
                cur.append(s[i : i + 2])
            i += 2
            continue
        if ch == "`":
            in_code = not in_code
            cur.append(ch)
            i += 1
            continue
        if ch == "$" and not in_code:
            if not in_math:
                # Only enter math mode if there is a closing $ later in the row
                if "$" in s[i + 1 :]:
                    in_math = True
            else:
                in_math = False
            cur.append(ch)
            i += 1
            continue
        if ch == "|" and not in_code and not in_math:
            cells.append("".join(cur).strip())
            cur = []
            i += 1
            continue
        cur.append(ch)
        i += 1
    cells.append("".join(cur).strip())
    return cells


def render_inline(text: str) -> str:
    """Convert inline Markdown (code, LaTeX math, links, bold, italic) to HTML."""
    tokens: list[str] = []

    def stash(fragment: str) -> str:
        idx = len(tokens)
        tokens.append(fragment)
        return f"\x00TOK{idx}\x00"

    # 1. Inline code (`...` or ``...``)
    def repl_code(m: re.Match[str]) -> str:
        return stash(f"<code>{html.escape(m.group(2))}</code>")

    text = re.sub(r"(`+)(.+?)\1", repl_code, text)

    # 2. Inline math ($...$) using recursive LaTeX-to-HTML converter
    def repl_math_expr(expr: str) -> str:
        return stash(f'<span class="math">{latex_to_html(expr, display=False)}</span>')

    text = replace_inline_math(text, repl_math_expr)

    # 3. Markdown links [label](url) — allow inline formatting/code inside label
    def repl_link(m: re.Match[str]) -> str:
        raw_label = m.group(1)
        url = html.escape(m.group(2).strip())
        # Escape label while preserving already-stashed tokens
        escaped_label = html.escape(raw_label)
        escaped_label = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped_label)
        escaped_label = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped_label)
        return stash(f'<a href="{url}">{escaped_label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # Escape remaining HTML text
    text = html.escape(text)

    # 4. Bold and italic
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*\n]+)\*", r"<em>\1</em>", text)

    # Restore tokens (in reverse so tokens nested inside links expand cleanly)
    for idx in range(len(tokens) - 1, -1, -1):
        text = text.replace(f"\x00TOK{idx}\x00", tokens[idx])
    return text


def _render_cover_banner(lang_cfg: dict[str, Any], chapter_count: int) -> str:
    book = lang_cfg["book"]
    kicker = book["kicker_template"].format(chapters=chapter_count)
    title = html.escape(book["title"])
    subtitle = html.escape(book["subtitle"])
    meta_html = book["meta_html"]
    return (
        '<div class="cover-banner">\n'
        f'  <div class="cover-kicker">{html.escape(kicker)}</div>\n'
        f'  <div class="cover-title">{title}</div>\n'
        f'  <div class="cover-subtitle">{subtitle}</div>\n'
        f'  <div class="cover-meta">{meta_html}</div>\n'
        "</div>"
    )


def md_to_html(
    md_text: str,
    *,
    chapter_filename: str = "",
    lang_cfg: dict[str, Any] | None = None,
    fallback_cfg: dict[str, Any] | None = None,
    chapter_count: int = 14,
    is_preface: bool = False,
) -> str:
    """Convert a chapter Markdown document into print-ready HTML."""
    cleaned_md = strip_github_nav(md_text)
    lines = cleaned_md.strip().splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    svg_html = (
        render_chapter_svg(chapter_filename, lang_cfg, fallback_cfg)
        if (chapter_filename and lang_cfg)
        else None
    )
    inserted_diagram = False

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if stripped in ("---", "***", "___"):
            out.append("<hr>")
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Single-line display math $$...$$
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            expr = stripped[2:-2].strip()
            out.append(f'<div class="math-block">{latex_to_html(expr, display=True)}</div>')
            i += 1
            continue

        # Multi-line display math $$ \n ... \n $$
        if stripped == "$$":
            math_lines: list[str] = []
            i += 1
            while i < n and lines[i].strip() != "$$":
                math_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            expr = " ".join(s.strip() for s in math_lines)
            out.append(f'<div class="math-block">{latex_to_html(expr, display=True)}</div>')
            continue

        # Headings (# through ####)
        if stripped.startswith("# "):
            title = stripped[2:].strip()
            if is_preface and lang_cfg:
                out.append(_render_cover_banner(lang_cfg, chapter_count))
                out.append(f'<h1 class="preface-h1">{render_inline(title)}</h1>')
            else:
                out.append(f"<h1>{render_inline(title)}</h1>")
            i += 1
            continue

        if stripped.startswith("## "):
            heading = stripped[3:].strip()
            out.append(f"<h2>{render_inline(heading)}</h2>")
            if svg_html and not inserted_diagram:
                out.append(svg_html)
                inserted_diagram = True
            i += 1
            continue

        if stripped.startswith("### "):
            out.append(f"<h3>{render_inline(stripped[4:].strip())}</h3>")
            i += 1
            continue

        if stripped.startswith("#### "):
            out.append(f"<h4>{render_inline(stripped[5:].strip())}</h4>")
            i += 1
            continue

        # Blockquote (supports multi-line & GitHub [!NOTE]/[!TIP]/[!IMPORTANT]/[!WARNING] alerts)
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                content = re.sub(r"^>\s?", "", lines[i].strip())
                if content:
                    bq_lines.append(content)
                i += 1
            if bq_lines:
                m_alert = re.match(r"^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", bq_lines[0], re.IGNORECASE)
                if m_alert:
                    kind = m_alert.group(1).upper()
                    rest_first = m_alert.group(2).strip()
                    body_parts = ([rest_first] if rest_first else []) + bq_lines[1:]
                    out.append(
                        f"<blockquote><strong>{kind}:</strong> {render_inline(' '.join(body_parts))}</blockquote>"
                    )
                else:
                    out.append(f"<blockquote>{render_inline(' '.join(bq_lines))}</blockquote>")
            continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            header_cells = _split_md_table_row(stripped)
            align_spec = _split_md_table_row(lines[i + 1])
            aligns: list[str] = []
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
                rows.append(_split_md_table_row(lines[i]))
                i += 1
            th_html = "".join(
                f'<th style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{render_inline(c)}</th>'
                for idx, c in enumerate(header_cells)
            )
            body_html: list[str] = []
            for r in rows:
                tds = "".join(
                    f'<td style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{render_inline(c)}</td>'
                    for idx, c in enumerate(r)
                )
                body_html.append(f"<tr>{tds}</tr>")
            out.append(f"<table><thead><tr>{th_html}</tr></thead><tbody>{''.join(body_html)}</tbody></table>")
            continue

        # Ordered list (supports indented continuation lines & $$ display math)
        if re.match(r"^\d+\.\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                i += 1
                sub_blocks, i = _collect_indented_subblocks(lines, i, n)
                items.append(f"<li>{render_inline(item_text)}{''.join(sub_blocks)}</li>")
            out.append(f"<ol>{''.join(items)}</ol>")
            continue

        # Unordered list (supports `- ` or `* ` plus indented $$ math & continuation lines)
        if stripped.startswith(("- ", "* ")):
            items = []
            while i < n and lines[i].strip().startswith(("- ", "* ")):
                item_text = lines[i].strip()[2:]
                i += 1
                sub_blocks, i = _collect_indented_subblocks(lines, i, n)
                items.append(f"<li>{render_inline(item_text)}{''.join(sub_blocks)}</li>")
            out.append(f"<ul>{''.join(items)}</ul>")
            continue

        # Paragraph
        para_lines = [stripped]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", ">", "|", "- ", "* ", "```", "$$"))
            and lines[i].strip() not in ("---", "***", "___")
            and not re.match(r"^\d+\.\s+", lines[i].strip())
        ):
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    # Fallback: if chapter had a diagram prefix but no H2 heading, append after H1/body
    if svg_html and not inserted_diagram:
        out.insert(1 if out else 0, svg_html)

    rendered_html = "\n".join(out)
    assert_no_unrendered_latex(rendered_html, context=chapter_filename or "markdown snippet")
    return rendered_html


def _collect_indented_subblocks(lines: list[str], i: int, n: int) -> tuple[list[str], int]:
    sub_blocks: list[str] = []
    while i < n and lines[i].startswith("  ") and lines[i].strip():
        sub = lines[i].strip()
        if sub.startswith("$$") and sub.endswith("$$") and len(sub) > 4:
            expr = sub[2:-2].strip()
            sub_blocks.append(f'<div class="math-block compact">{latex_to_html(expr, display=True)}</div>')
            i += 1
        elif sub.startswith(("- ", "* ")):
            sub_blocks.append(f"<div class='list-cont'>&bull; {render_inline(sub[2:])}</div>")
            i += 1
        else:
            sub_blocks.append(f"<div class='list-cont'>{render_inline(sub)}</div>")
            i += 1
    return sub_blocks, i


# ---------------------------------------------------------------------------
# Print CSS Template (CJK + Typographic Math Ready)
# ---------------------------------------------------------------------------


def build_css(lang_cfg: dict[str, Any]) -> str:
    book = lang_cfg["book"]
    header_right = book["header_right"].replace('"', '\\"')
    footer_left = book["footer_left"].replace('"', '\\"')
    is_cjk = lang_cfg.get("code", "").startswith(("zh", "ja", "ko"))
    header_style = "normal" if is_cjk else "italic"

    return f"""
@page {{
  size: letter;
  margin: 0.58in 0.65in 0.58in 0.65in;
  @top-right {{
    content: "{header_right}";
    font-family: Georgia, "Noto Serif CJK SC", "Source Han Serif SC", "Times New Roman", serif;
    font-size: 7.6pt;
    font-style: {header_style};
    color: #555555;
  }}
  @bottom-left {{
    content: "{footer_left}";
    font-family: Georgia, "Noto Serif CJK SC", "Source Han Serif SC", "Times New Roman", serif;
    font-size: 7.5pt;
    color: #555555;
  }}
  @bottom-right {{
    content: counter(page) " / " counter(pages);
    font-family: Georgia, "Noto Serif CJK SC", "Source Han Serif SC", "Times New Roman", serif;
    font-size: 7.8pt;
    color: #222222;
  }}
}}

@page :first {{
  @top-right {{ content: normal; }}
}}

* {{ box-sizing: border-box; }}

body {{
  font-family: Georgia, "Charter", "Noto Serif CJK SC", "Source Han Serif SC", "Times New Roman", serif;
  font-size: 8.9pt;
  line-height: {"1.52" if is_cjk else "1.41"};
  color: #111111;
  margin: 0;
  padding: 0;
}}

section.chapter {{
  page-break-before: always;
}}

section.chapter.first {{
  page-break-before: avoid;
}}

.cover-banner {{
  background: #ffffff;
  color: #111111;
  padding: 6px 0 10px 0;
  border-top: 2px solid #111111;
  border-bottom: 1px solid #111111;
  margin-bottom: 11px;
}}

.cover-kicker {{
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "Noto Sans CJK SC", "Helvetica Neue", Arial, sans-serif;
  font-size: 7.0pt;
  letter-spacing: 1.2px;
  text-transform: uppercase;
  color: #555555;
  font-weight: 600;
  margin-bottom: 3px;
}}

.cover-title {{
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "Noto Sans CJK SC", Georgia, serif;
  font-size: 18.5pt;
  font-weight: 700;
  letter-spacing: -0.2px;
  line-height: 1.18;
  color: #111111;
}}

.cover-subtitle {{
  font-size: 10.4pt;
  font-style: {header_style};
  color: #333333;
  margin-top: 2px;
  font-weight: 400;
}}

.cover-meta {{
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "Noto Sans CJK SC", "Helvetica Neue", Arial, sans-serif;
  font-size: 7.6pt;
  color: #555555;
  margin-top: 6px;
}}

.cover-meta code {{
  background: #f3f3f3;
  color: #111111;
  padding: 1px 4px;
  border-radius: 2px;
}}

h1, h2, h3, h4 {{
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "Noto Sans CJK SC", Georgia, sans-serif;
  color: #111111;
}}

h1 {{
  font-size: 13.8pt;
  font-weight: 700;
  border-bottom: 1.2px solid #111111;
  padding-bottom: 4px;
  margin: 0 0 8px 0;
  line-height: 1.24;
}}

h1.preface-h1 {{
  font-size: 11.6pt;
  border-bottom: 0.75px solid #999999;
  margin-bottom: 6px;
}}

h2 {{
  font-size: 10.2pt;
  font-weight: 700;
  margin: 9px 0 4px 0;
  line-height: 1.28;
}}

h3 {{
  font-size: 9.3pt;
  font-weight: 700;
  margin: 7px 0 3px 0;
  line-height: 1.28;
}}

h4 {{
  font-size: 8.9pt;
  font-weight: 700;
  margin: 5px 0 2px 0;
}}

hr {{
  border: none;
  border-top: 0.6px solid #cccccc;
  margin: 7px 0;
}}

p {{
  margin: 0 0 5.5px 0;
}}

ul, ol {{
  margin: 3px 0 6.5px 0;
  padding-left: 17px;
}}

li {{
  margin-bottom: 3px;
}}

.list-cont {{
  margin-top: 2px;
}}

a {{
  color: #111111;
  text-decoration: underline;
  text-decoration-color: #999999;
  text-underline-offset: 2px;
}}

code {{
  font-family: "SFMono-Regular", Menlo, Monaco, Consolas, "Noto Sans Mono CJK SC", monospace;
  font-size: 7.8pt;
  background: #f4f4f4;
  color: #111111;
  padding: 1px 3.5px;
  border-radius: 2px;
}}

pre {{
  background: #f7f7f7;
  color: #111111;
  border: 0.75px solid #cccccc;
  padding: 6px 9px;
  border-radius: 2px;
  margin: 5px 0 7px 0;
  overflow: hidden;
  white-space: pre-wrap;
  overflow-wrap: break-word;
}}

pre code {{
  background: transparent;
  color: #111111;
  padding: 0;
  font-size: 7.9pt;
}}

blockquote {{
  margin: 6px 0;
  padding: 5px 10px;
  background: #fafafa;
  border-left: 2.2px solid #333333;
  color: #222222;
  font-size: 8.5pt;
}}

.math-block {{
  text-align: center;
  background: #ffffff;
  border-top: 0.5px solid #dddddd;
  border-bottom: 0.5px solid #dddddd;
  padding: 5px 8px;
  margin: 5px 0 6px 0;
  font-family: Georgia, "Times New Roman", "Noto Serif CJK SC", serif;
  font-size: 9.8pt;
  color: #111111;
}}

.math-block.compact {{
  padding: 3.5px 6px;
  margin: 3.5px 0;
  font-size: 9.2pt;
}}

.math {{
  font-family: Georgia, "Times New Roman", "Noto Serif CJK SC", serif;
  white-space: nowrap;
}}

.mtext, .mrm, .mop {{
  font-style: normal;
}}

.mop {{
  padding-right: 1px;
}}

.mbigop {{
  font-size: 1.15em;
  vertical-align: -0.05em;
}}

.mfrac {{
  display: inline-block;
  vertical-align: middle;
  text-align: center;
  font-size: 0.88em;
  line-height: 1.12;
  margin: 0 1.5px;
}}

.mfrac.inline {{
  font-size: 0.80em;
  line-height: 1.05;
}}

.mfrac > .mnum {{
  display: block;
  padding: 0 2px 1px 2px;
  border-bottom: 0.65px solid #111111;
}}

.mfrac > .mden {{
  display: block;
  padding: 1px 2px 0 2px;
}}

.mbinom {{
  display: inline-block;
  vertical-align: middle;
  white-space: nowrap;
  margin: 0 1px;
}}

.mbinom-stack {{
  display: inline-block;
  vertical-align: middle;
  text-align: center;
  font-size: 0.82em;
  line-height: 1.08;
}}

.mbinom-top, .mbinom-bot {{
  display: block;
  padding: 0 1.5px;
}}

.mrad {{
  font-size: 1.05em;
  vertical-align: baseline;
}}

.msqrt {{
  border-top: 0.65px solid #111111;
  padding: 0 1.5px;
}}

.moverline {{
  border-top: 0.65px solid #111111;
  padding-top: 0.5px;
}}

.munderline {{
  border-bottom: 0.65px solid #111111;
}}

.maccent {{
  display: inline-block;
  position: relative;
  text-align: center;
  vertical-align: baseline;
}}

.maccent-mark {{
  display: block;
  font-size: 0.68em;
  line-height: 0.6;
  margin-bottom: -1px;
}}

.maccent-base {{
  display: block;
}}

.menv-grid {{
  display: inline-table;
  vertical-align: middle;
}}

.menv-row {{
  display: table-row;
}}

.menv-cell {{
  display: table-cell;
  padding: 1px 4px;
  text-align: left;
}}

table {{
  width: 100%;
  border-collapse: collapse;
  margin: 5.5px 0 7.5px 0;
  font-size: 7.8pt;
  line-height: 1.32;
  border-top: 1.3px solid #111111;
  border-bottom: 1.3px solid #111111;
}}

thead tr {{
  background: #f7f7f7;
  color: #111111;
  border-bottom: 0.8px solid #444444;
}}

th {{
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "Noto Sans CJK SC", Georgia, sans-serif;
  padding: 4px 5.5px;
  font-weight: 700;
  border: none;
}}

th code {{
  background: #eaeaea;
  color: #111111;
}}

td {{
  padding: 3.2px 5.5px;
  border: none;
  border-bottom: 0.4px solid #e2e2e2;
  vertical-align: top;
}}

tbody tr:last-child td {{
  border-bottom: none;
}}

.diagram {{
  margin: 4px 0 6px 0;
}}
"""


# ---------------------------------------------------------------------------
# Manifest Loading & Multi-Language Build Driver
# ---------------------------------------------------------------------------


def load_i18n_manifest(manifest_path: Path = DEFAULT_MANIFEST) -> dict[str, Any]:
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def get_active_languages(root: Path, manifest: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    active: list[tuple[str, dict[str, Any]]] = []
    for code, cfg in manifest["languages"].items():
        chapters_dir = root / cfg["chapters_dir"]
        if chapters_dir.is_dir() and any(chapters_dir.glob("*.md")):
            active.append((code, cfg))
    return active


def find_cli_cmd(name: str) -> list[str]:
    """Find a CLI command in the active venv bin/, system PATH, or `python -m <name>`."""
    venv_candidate = Path(sys.executable).parent / name
    if venv_candidate.is_file() and os.access(venv_candidate, os.X_OK):
        return [str(venv_candidate)]
    found = shutil.which(name)
    if found:
        return [found]
    return [sys.executable, "-m", name]


def build_language_pdf(
    lang_code: str,
    lang_cfg: dict[str, Any],
    *,
    root: Path = ROOT,
    fallback_cfg: dict[str, Any] | None = None,
    build_dir: Path | None = None,
) -> tuple[Path, int]:
    """Compile a single language's Markdown chapters into its target PDF and verify page count."""
    chapters_dir = root / lang_cfg["chapters_dir"]
    if not chapters_dir.is_dir():
        raise RuntimeError(f"[{lang_code}] Chapters directory does not exist: {chapters_dir}")

    chapter_files = sorted(chapters_dir.glob("*.md"))
    if len(chapter_files) < 12:
        raise RuntimeError(
            f"[{lang_code}] Expected at least 12 chapter files in {chapters_dir}, found {len(chapter_files)}"
        )

    chapter_count = len(chapter_files)
    sections: list[str] = []
    for idx, path in enumerate(chapter_files):
        text = path.read_text(encoding="utf-8")
        body = md_to_html(
            text,
            chapter_filename=path.name,
            lang_cfg=lang_cfg,
            fallback_cfg=fallback_cfg,
            chapter_count=chapter_count,
            is_preface=(idx == 0),
        )
        cls = "chapter first" if idx == 0 else "chapter"
        sections.append(f'<section class="{cls}">\n{body}\n</section>')

    html_lang = html.escape(lang_cfg.get("html_lang", lang_code))
    doc_title = html.escape(lang_cfg["book"]["full_title"])
    css = build_css(lang_cfg)

    full_html = (
        "<!DOCTYPE html>\n"
        f'<html lang="{html_lang}">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        f"  <title>{doc_title}</title>\n"
        f"  <style>{css}</style>\n"
        "</head>\n"
        "<body>\n"
        + "\n".join(sections)
        + "\n</body>\n</html>\n"
    )

    assert_no_unrendered_latex(full_html, context=f"{lang_code} full HTML")

    out_build_dir = build_dir or (root / "build")
    out_build_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_build_dir / f"book-{lang_code}.html"
    html_path.write_text(full_html, encoding="utf-8")

    output_pdf = root / lang_cfg["pdf"]
    output_pdf.parent.mkdir(parents=True, exist_ok=True)

    weasyprint_cmd = find_cli_cmd("weasyprint")
    subprocess.run([*weasyprint_cmd, str(html_path), str(output_pdf)], check=True)

    pages = 0
    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo:
        info = subprocess.check_output([pdfinfo, str(output_pdf)], text=True)
        m = re.search(r"Pages:\s+(\d+)", info)
        if m:
            pages = int(m.group(1))
            print(f"Built [{lang_code}] {output_pdf.name}: {pages} pages ({chapter_count} chapters)")
            if pages < chapter_count:
                raise RuntimeError(
                    f"[{lang_code}] Expected pdf_pages >= {chapter_count} chapters, got {pages}"
                )
            return output_pdf, pages

    print(f"Built [{lang_code}] {output_pdf.name} ({chapter_count} chapters)")
    return output_pdf, pages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build multi-language AI Benchmark Book PDFs.")
    parser.add_argument(
        "--lang",
        default="all",
        help="Language code to build (e.g. 'en', 'zh-CN') or 'all' for all active languages (default: all).",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="Repository root directory.",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=None,
        help="Path to i18n/languages.json (defaults to <root>/i18n/languages.json).",
    )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    manifest_path = (args.manifest or (root / "i18n" / "languages.json")).resolve()
    manifest = load_i18n_manifest(manifest_path)
    languages = manifest["languages"]
    default_code = manifest["default_language"]
    default_cfg = languages[default_code]

    if args.lang == "all":
        targets = get_active_languages(root, manifest)
        if not targets:
            raise RuntimeError(f"No active language directories found under {root}")
    else:
        if args.lang not in languages:
            valid = ", ".join(["all", *languages.keys()])
            raise SystemExit(f"Unknown --lang '{args.lang}'. Valid choices: {valid}")
        targets = [(args.lang, languages[args.lang])]

    for code, cfg in targets:
        build_language_pdf(code, cfg, root=root, fallback_cfg=default_cfg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
