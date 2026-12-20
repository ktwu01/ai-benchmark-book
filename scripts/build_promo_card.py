#!/usr/bin/env python3
"""Reusable 3:4 vertical promotional poster generator for ai-benchmark-book.

Reads all text, cards, stats, BFE bands, and version metadata from an editable
JSON file (`docs/assets/promo-config.json`) so you can update copy, titles,
or numbers without touching Python code.

Outputs 4 Retina 3:4 vertical posters (1800x2400 px by default):
  - docs/assets/promo-zh-dark.png   (Chinese · Dark theme)
  - docs/assets/promo-zh-light.png  (Chinese · White/Light theme)
  - docs/assets/promo-en-dark.png   (English · Dark theme)
  - docs/assets/promo-en-light.png  (English · White/Light theme)

Usage examples:
  # Regenerate all 4 posters from docs/assets/promo-config.json
  python3 scripts/build_promo_card.py

  # Override version badge or build a single variant
  python3 scripts/build_promo_card.py --set-version v0.3.0 --lang zh --theme light

  # Export standalone HTML files for live editing/preview in any browser
  python3 scripts/build_promo_card.py --export-html
"""

from __future__ import annotations

import argparse
import html
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "docs" / "assets" / "promo-config.json"
DEFAULT_OUT_DIR = ROOT / "docs" / "assets"
BUILD_DIR = ROOT / "build" / "promo-cards"

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "page_bg": "#070d1a",
        "canvas_bg": "linear-gradient(155deg, #070e1e 0%, #0d1b36 52%, #081529 100%)",
        "text_primary": "#f8fafc",
        "text_title": "#ffffff",
        "text_secondary": "#cbd5e1",
        "text_muted": "#94a3b8",
        "title_hl": "#38bdf8",
        "kicker_bg": "rgba(56, 189, 248, 0.14)",
        "kicker_border": "rgba(56, 189, 248, 0.42)",
        "kicker_text": "#7dd3fc",
        "pill_bg": "rgba(45, 212, 191, 0.14)",
        "pill_border": "rgba(45, 212, 191, 0.42)",
        "pill_text": "#5eead4",
        "panel_bg": "rgba(15, 23, 42, 0.78)",
        "panel_border": "rgba(148, 163, 184, 0.24)",
        "card_bg": "rgba(30, 41, 59, 0.78)",
        "card_border": "rgba(100, 116, 139, 0.30)",
        "section_heading": "#93c5fd",
        "role_bg": "rgba(56, 189, 248, 0.16)",
        "role_text": "#7dd3fc",
        "quote_bg": "rgba(56, 189, 248, 0.10)",
        "quote_border": "rgba(56, 189, 248, 0.28)",
        "quote_lead": "#7dd3fc",
        "quote_text": "#e2e8f0",
        "accent_sky": "#38bdf8",
        "accent_teal": "#2dd4bf",
        "accent_indigo": "#818cf8",
        "accent_amber": "#fbbf24",
        "accent_rose": "#fb7185",
        "b1_badge_bg": "#93c5fd",
        "b1_badge_fg": "#0f172a",
        "b1_share": "#93c5fd",
        "b2_badge_bg": "#5eead4",
        "b2_badge_fg": "#0f172a",
        "b2_share": "#5eead4",
        "b3_badge_bg": "#fcd34d",
        "b3_badge_fg": "#0f172a",
        "b3_share": "#fcd34d",
        "b4_badge_bg": "#fda4af",
        "b4_badge_fg": "#0f172a",
        "b4_share": "#fda4af",
        "chip_bg": "rgba(51, 65, 85, 0.65)",
        "chip_border": "rgba(148, 163, 184, 0.26)",
        "chip_text": "#e2e8f0",
        "footer_border": "rgba(148, 163, 184, 0.24)",
        "link_text": "#7dd3fc",
        "sep_text": "#475569",
    },
    "light": {
        "page_bg": "#ffffff",
        "canvas_bg": "linear-gradient(160deg, #ffffff 0%, #f8fafc 58%, #f1f5f9 100%)",
        "text_primary": "#0f172a",
        "text_title": "#091122",
        "text_secondary": "#334155",
        "text_muted": "#64748b",
        "title_hl": "#0284c7",
        "kicker_bg": "#eff6ff",
        "kicker_border": "#bfdbfe",
        "kicker_text": "#1d4ed8",
        "pill_bg": "#f0fdfa",
        "pill_border": "#99f6e4",
        "pill_text": "#0f766e",
        "panel_bg": "#ffffff",
        "panel_border": "#cbd5e1",
        "card_bg": "#f8fafc",
        "card_border": "#cbd5e1",
        "section_heading": "#1e40af",
        "role_bg": "#e0f2fe",
        "role_text": "#0369a1",
        "quote_bg": "#eff6ff",
        "quote_border": "#bfdbfe",
        "quote_lead": "#1d4ed8",
        "quote_text": "#1e293b",
        "accent_sky": "#0284c7",
        "accent_teal": "#0d9488",
        "accent_indigo": "#4f46e5",
        "accent_amber": "#d97706",
        "accent_rose": "#e11d48",
        "b1_badge_bg": "#dbeafe",
        "b1_badge_fg": "#1e3a8a",
        "b1_share": "#1d4ed8",
        "b2_badge_bg": "#ccfbf1",
        "b2_badge_fg": "#134e4a",
        "b2_share": "#0f766e",
        "b3_badge_bg": "#fef3c7",
        "b3_badge_fg": "#78350f",
        "b3_share": "#b45309",
        "b4_badge_bg": "#ffe4e6",
        "b4_badge_fg": "#881337",
        "b4_share": "#be123c",
        "chip_bg": "#f1f5f9",
        "chip_border": "#cbd5e1",
        "chip_text": "#1e293b",
        "footer_border": "#cbd5e1",
        "link_text": "#0369a1",
        "sep_text": "#94a3b8",
    },
}


def esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def render_poster_html(
    meta: dict[str, Any],
    loc: dict[str, Any],
    theme_name: str,
) -> str:
    t = THEMES[theme_name]
    w = int(meta.get("width_px", 900))
    h = int(meta.get("height_px", 1200))
    version = str(meta.get("version", "v0.2.0"))
    bfe_version = str(meta.get("bfe_version", "BFE 1.1"))

    edition_badge = str(loc["edition_badge"]).format(
        version=version, bfe_version=bfe_version
    )
    is_zh = loc.get("html_lang", "").startswith("zh")
    title_margin = "-10px" if loc.get("title_prefix") == "《" else "0px"
    title_size = "36px" if is_zh else "38px"

    projects_html: list[str] = []
    for p in loc["projects"]:
        acc = p.get("accent", "sky")
        projects_html.append(
            f"""
            <div class="bench-card acc-{esc(acc)}">
              <div class="bench-name">
                <span>{esc(p['name'])}</span>
                <span class="role-tag">{esc(p['role'])}</span>
              </div>
              <div class="bench-desc">{esc(p['desc'])}</div>
            </div>"""
        )

    stats_html: list[str] = []
    for s in loc["stats"]:
        acc = s.get("accent", "sky")
        stats_html.append(
            f"""
            <div class="stat-box">
              <div class="stat-num num-{esc(acc)}">{esc(s['num'])}</div>
              <div class="stat-cap">{esc(s['cap'])}</div>
            </div>"""
        )

    bands_html: list[str] = []
    for b in loc["bands"]:
        bc = b.get("band_class", "b1")
        bands_html.append(
            f"""
            <div class="band-row">
              <div class="band-left">
                <span class="band-badge {esc(bc)}">{esc(b['badge'])}</span>
                <div class="band-text">
                  <span class="band-title">{esc(b['title'])}</span>
                  <span class="band-levels">{esc(b['levels'])}</span>
                </div>
              </div>
              <span class="band-share {esc(bc)}">{esc(b['share'])}</span>
            </div>"""
        )

    pillars_html = "\n".join(
        f'<span class="pillar-chip">{esc(chip)}</span>' for chip in loc["pillars"]
    )
    links_html = '<span class="sep">|</span>'.join(
        esc(link) for link in loc["links"]
    )

    return f"""<!DOCTYPE html>
<html lang="{esc(loc.get('html_lang', 'en'))}">
<head>
<meta charset="utf-8">
<style>
  @page {{
    size: {w}px {h}px;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  html, body {{
    width: {w}px;
    height: {h}px;
    overflow: hidden;
    background: {t['page_bg']};
    color: {t['text_primary']};
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    position: relative;
    width: {w}px;
    height: {h}px;
    padding: 30px 36px 24px 36px;
    background: {t['canvas_bg']};
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .accent-bar {{
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 6px;
    background: linear-gradient(90deg, #0284c7 0%, #14b8a6 36%, #6366f1 70%, #f59e0b 100%);
  }}

  /* Header */
  .header {{
    display: flex;
    flex-direction: column;
  }}
  .top-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
  }}
  .kicker {{
    display: inline-block;
    padding: 4.5px 11px;
    border-radius: 999px;
    background: {t['kicker_bg']};
    border: 1px solid {t['kicker_border']};
    color: {t['kicker_text']};
    font-size: 10.4px;
    font-weight: 700;
    letter-spacing: 0.02em;
    white-space: nowrap;
  }}
  .edition-pill {{
    display: inline-block;
    padding: 4.5px 12px;
    border-radius: 6px;
    background: {t['pill_bg']};
    border: 1px solid {t['pill_border']};
    color: {t['pill_text']};
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 11.5px;
    font-weight: 700;
    white-space: nowrap;
  }}
  .book-title {{
    font-size: {title_size};
    font-weight: 800;
    line-height: 1.18;
    color: {t['text_title']};
    letter-spacing: -0.015em;
    margin-left: {title_margin};
    white-space: nowrap;
  }}
  .book-title .hl {{
    color: {t['title_hl']};
  }}
  .book-sub-primary {{
    margin-top: 6px;
    font-size: 15.5px;
    color: {t['text_primary']};
    font-weight: 600;
    white-space: nowrap;
  }}
  .book-sub-secondary {{
    margin-top: 3px;
    font-size: 12.2px;
    color: {t['text_muted']};
    font-weight: 400;
    white-space: nowrap;
  }}

  /* Shared Panel & Section Labels */
  .panel {{
    width: 828px;
    background: {t['panel_bg']};
    border: 1px solid {t['panel_border']};
    border-radius: 14px;
    padding: 14px 16px;
  }}
  .section-label {{
    font-size: 12px;
    font-weight: 700;
    color: {t['section_heading']};
    letter-spacing: 0.03em;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    white-space: nowrap;
  }}
  .section-label span.sub {{
    color: {t['text_muted']};
    font-weight: 600;
    font-size: 10.8px;
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
  }}

  /* Section 1: 8 Projects Grid (2x4) */
  .bench-grid {{
    display: flex;
    flex-wrap: wrap;
    gap: 9px 12px;
  }}
  .bench-card {{
    width: 391px;
    height: 82px;
    background: {t['card_bg']};
    border: 1px solid {t['card_border']};
    border-left: 3.5px solid {t['accent_sky']};
    border-radius: 9px;
    padding: 8px 11px;
  }}
  .bench-card.acc-sky {{ border-left-color: {t['accent_sky']}; }}
  .bench-card.acc-teal {{ border-left-color: {t['accent_teal']}; }}
  .bench-card.acc-indigo {{ border-left-color: {t['accent_indigo']}; }}
  .bench-card.acc-amber {{ border-left-color: {t['accent_amber']}; }}
  .bench-name {{
    font-size: 13px;
    font-weight: 700;
    color: {t['text_primary']};
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 4px;
    white-space: nowrap;
  }}
  .role-tag {{
    font-size: 9.8px;
    font-weight: 700;
    padding: 1.5px 6.5px;
    border-radius: 4px;
    background: {t['role_bg']};
    color: {t['role_text']};
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    white-space: nowrap;
  }}
  .bench-desc {{
    font-size: 11px;
    line-height: 1.38;
    color: {t['text_secondary']};
  }}

  .quote-strip {{
    margin-top: 10px;
    padding: 8.5px 12px;
    border-radius: 9px;
    background: {t['quote_bg']};
    border: 1px solid {t['quote_border']};
    font-size: 11.4px;
    color: {t['quote_text']};
    line-height: 1.44;
  }}
  .quote-strip strong {{
    color: {t['quote_lead']};
  }}

  /* Section 2: 4 Quantitative Callouts */
  .stats-row {{
    display: flex;
    gap: 10px;
    width: 828px;
  }}
  .stat-box {{
    width: 199.5px;
    height: 98px;
    background: {t['panel_bg']};
    border: 1px solid {t['panel_border']};
    border-radius: 12px;
    padding: 10px 12px;
  }}
  .stat-num {{
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 19px;
    font-weight: 800;
    line-height: 1.15;
    white-space: nowrap;
  }}
  .num-sky {{ color: {t['accent_sky']}; }}
  .num-teal {{ color: {t['accent_teal']}; }}
  .num-amber {{ color: {t['accent_amber']}; }}
  .num-rose {{ color: {t['accent_rose']}; }}
  .stat-cap {{
    margin-top: 5px;
    font-size: 10.6px;
    line-height: 1.35;
    color: {t['text_secondary']};
  }}

  /* Section 3: BFE 1.1 L0-L12 4-Band Ladder */
  .band-list {{
    display: flex;
    flex-direction: column;
    gap: 7px;
  }}
  .band-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6.5px 11px;
    border-radius: 8px;
    background: {t['card_bg']};
    border: 1px solid {t['card_border']};
  }}
  .band-left {{
    display: flex;
    align-items: center;
    gap: 11px;
  }}
  .band-text {{
    display: flex;
    flex-direction: column;
    gap: 1.5px;
  }}
  .band-badge {{
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 10.8px;
    font-weight: 700;
    padding: 4px 8px;
    border-radius: 5px;
    min-width: 96px;
    text-align: center;
    white-space: nowrap;
  }}
  .band-badge.b1 {{ background: {t['b1_badge_bg']}; color: {t['b1_badge_fg']}; }}
  .band-badge.b2 {{ background: {t['b2_badge_bg']}; color: {t['b2_badge_fg']}; }}
  .band-badge.b3 {{ background: {t['b3_badge_bg']}; color: {t['b3_badge_fg']}; }}
  .band-badge.b4 {{ background: {t['b4_badge_bg']}; color: {t['b4_badge_fg']}; }}
  .band-title {{
    font-size: 12px;
    font-weight: 700;
    color: {t['text_primary']};
    white-space: nowrap;
  }}
  .band-levels {{
    font-size: 9.8px;
    color: {t['text_secondary']};
    white-space: nowrap;
  }}
  .band-share {{
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 10.5px;
    font-weight: 700;
    white-space: nowrap;
  }}
  .band-share.b1 {{ color: {t['b1_share']}; }}
  .band-share.b2 {{ color: {t['b2_share']}; }}
  .band-share.b3 {{ color: {t['b3_share']}; }}
  .band-share.b4 {{ color: {t['b4_share']}; }}

  .pillars {{
    margin-top: 10px;
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }}
  .pillar-chip {{
    font-size: 10.5px;
    font-weight: 500;
    color: {t['chip_text']};
    background: {t['chip_bg']};
    border: 1px solid {t['chip_border']};
    padding: 3.5px 9px;
    border-radius: 5px;
    white-space: nowrap;
  }}

  /* Footer */
  .footer {{
    width: 828px;
    padding-top: 9px;
    border-top: 1px solid {t['footer_border']};
    display: flex;
    flex-direction: column;
    gap: 4px;
    font-size: 11.2px;
    white-space: nowrap;
  }}
  .footer-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .author {{
    font-weight: 700;
    color: {t['text_primary']};
  }}
  .author span {{
    color: {t['text_muted']};
    font-weight: 400;
    margin-left: 7px;
  }}
  .footer-tag {{
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 10.2px;
    color: {t['text_muted']};
  }}
  .links {{
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 10.8px;
    color: {t['link_text']};
    font-weight: 700;
  }}
  .links span.sep {{
    color: {t['sep_text']};
    margin: 0 8px;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="accent-bar"></div>

    <div class="header">
      <div class="top-row">
        <div class="kicker">{esc(loc['kicker'])}</div>
        <div class="edition-pill">{esc(edition_badge)}</div>
      </div>
      <div class="book-title">{esc(loc.get('title_prefix', ''))}<span class="hl">{esc(loc['title_highlight'])}</span>{esc(loc['title_main'])}</div>
      <div class="book-sub-primary">{esc(loc['subtitle_primary'])}</div>
      <div class="book-sub-secondary">{esc(loc['subtitle_secondary'])}</div>
    </div>

    <div class="panel">
      <div class="section-label">
        <span>{esc(loc['projects_heading'])}</span>
        <span class="sub">{esc(loc['projects_sub'])}</span>
      </div>
      <div class="bench-grid">
        {''.join(projects_html)}
      </div>
      <div class="quote-strip">
        <strong>{esc(loc['quote_lead'])}</strong> {esc(loc['quote_body'])}
      </div>
    </div>

    <div class="stats-row">
      {''.join(stats_html)}
    </div>

    <div class="panel">
      <div class="section-label">
        <span>{esc(loc['ladder_heading'])}</span>
        <span class="sub">{esc(loc['ladder_sub'])}</span>
      </div>
      <div class="band-list">
        {''.join(bands_html)}
      </div>
      <div class="pillars">
        {pillars_html}
      </div>
    </div>

    <div class="footer">
      <div class="footer-top">
        <div class="author">{esc(loc['author_name'])}<span>The University of Texas at Austin · Benchmark Radar</span></div>
        <div class="footer-tag">python3 calculations/calc.py book-examples</div>
      </div>
      <div class="links">{links_html}</div>
    </div>
  </div>
</body>
</html>
"""


def find_chrome_binary() -> str | None:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return str(c)
    return None


def render_png(
    html_text: str,
    out_png: Path,
    *,
    width_px: int,
    height_px: int,
    scale: int,
    export_html_dir: Path | None = None,
) -> None:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    stem = out_png.stem
    html_path = BUILD_DIR / f"{stem}.html"
    html_path.write_text(html_text, encoding="utf-8")

    if export_html_dir is not None:
        export_html_dir.mkdir(parents=True, exist_ok=True)
        (export_html_dir / f"{stem}.html").write_text(html_text, encoding="utf-8")

    weasy_bin = shutil.which("weasyprint")
    pdftoppm_bin = shutil.which("pdftoppm")
    env = os.environ.copy()
    if Path("/opt/homebrew/lib").is_dir() and "DYLD_FALLBACK_LIBRARY_PATH" not in env:
        env["DYLD_FALLBACK_LIBRARY_PATH"] = "/opt/homebrew/lib"

    if weasy_bin and pdftoppm_bin:
        pdf_path = BUILD_DIR / f"{stem}.pdf"
        subprocess.run(
            [weasy_bin, str(html_path), str(pdf_path)],
            check=True,
            env=env,
        )
        dpi = 96 * scale
        prefix = out_png.with_suffix("")
        subprocess.run(
            [pdftoppm_bin, "-png", "-r", str(dpi), "-singlefile", str(pdf_path), str(prefix)],
            check=True,
            env=env,
        )
        return

    chrome_bin = find_chrome_binary()
    if chrome_bin:
        subprocess.run(
            [
                chrome_bin,
                "--headless",
                "--disable-gpu",
                "--hide-scrollbars",
                f"--window-size={width_px},{height_px}",
                f"--force-device-scale-factor={scale}",
                f"--screenshot={out_png}",
                html_path.resolve().as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return

    raise RuntimeError(
        "Neither (weasyprint + pdftoppm) nor Google Chrome/Chromium was found to render PNGs. "
        "Pass --export-html to export standalone HTML posters."
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Build reusable 3:4 vertical promo posters (zh/en x dark/light) from JSON config."
    )
    p.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG,
        help="Path to promo-config.json (default: docs/assets/promo-config.json).",
    )
    p.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Directory for rendered PNGs (default: docs/assets/).",
    )
    p.add_argument(
        "--lang",
        choices=("zh", "en", "all"),
        default="all",
        help="Language variant(s) to render (default: all).",
    )
    p.add_argument(
        "--theme",
        choices=("dark", "light", "all"),
        default="all",
        help="Color theme(s) to render (default: all).",
    )
    p.add_argument(
        "--set-version",
        default=None,
        help="Optional version override (e.g. --set-version v0.3.0).",
    )
    p.add_argument(
        "--export-html",
        action="store_true",
        help="Also write standalone .html poster files into --out-dir for browser preview/editing.",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    meta = dict(cfg.get("meta", {}))
    if args.set_version:
        meta["version"] = args.set_version

    width_px = int(meta.get("width_px", 900))
    height_px = int(meta.get("height_px", 1200))
    scale = int(meta.get("scale", 2))

    langs = ("zh", "en") if args.lang == "all" else (args.lang,)
    themes = ("dark", "light") if args.theme == "all" else (args.theme,)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    html_dir = args.out_dir if args.export_html else None

    for lang in langs:
        loc = cfg["locales"][lang]
        for theme in themes:
            html_str = render_poster_html(meta, loc, theme)
            out_png = args.out_dir / f"promo-{lang}-{theme}.png"
            render_png(
                html_str,
                out_png,
                width_px=width_px,
                height_px=height_px,
                scale=scale,
                export_html_dir=html_dir,
            )
            print(
                f"Built {out_png.relative_to(ROOT) if out_png.is_relative_to(ROOT) else out_png} "
                f"({width_px * scale}x{height_px * scale}, {out_png.stat().st_size:,} bytes)"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
