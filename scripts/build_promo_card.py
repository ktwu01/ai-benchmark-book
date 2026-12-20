#!/usr/bin/env python3
"""Reusable 3:4 vertical promotional poster generator for ai-benchmark-book.

Zero third-party Python package dependencies required:
  - Reads all text, project cards, stats, BFE bands, and GitHub URL/QR target
    from `docs/assets/promo-config.json`.
  - Includes a built-in pure-Python ISO/IEC 18004 QR Code (ECC-M) vector SVG
    encoder so changing `"qr_url"` in `promo-config.json` automatically mints a
    fresh, crisp vector QR code without installing any pip packages.
  - Renders 4 Retina 3:4 vertical posters (1800x2400 px):
      * docs/assets/promo-zh-dark.png
      * docs/assets/promo-zh-light.png
      * docs/assets/promo-en-dark.png
      * docs/assets/promo-en-light.png
"""

from __future__ import annotations

import argparse
import base64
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
LOGOS_DIR = ROOT / "docs" / "assets" / "logos"
BUILD_DIR = ROOT / "build" / "promo-cards"

# ---------------------------------------------------------------------------
# Pure-Python ISO/IEC 18004 QR Code Matrix Generator (Byte Mode, ECC Level M)
# Supports Versions 1..6 (up to 106 UTF-8 bytes at ECC-M).
# ---------------------------------------------------------------------------

# (version): (total_data_codewords, ec_codewords_per_block, num_blocks, alignment_centers)
_QR_V_M: dict[int, tuple[int, int, int, tuple[int, ...]]] = {
    1: (16, 10, 1, ()),
    2: (28, 16, 1, (6, 18)),
    3: (44, 26, 1, (6, 22)),
    4: (64, 18, 2, (6, 26)),
    5: (86, 24, 2, (6, 30)),
    6: (108, 16, 4, (6, 34)),
}


def _gf_tables() -> tuple[list[int], list[int]]:
    exp = [0] * 512
    log = [0] * 256
    x = 1
    for i in range(255):
        exp[i] = x
        log[x] = i
        x <<= 1
        if x & 0x100:
            x ^= 0x11D
    for i in range(255, 512):
        exp[i] = exp[i - 255]
    return exp, log


_GF_EXP, _GF_LOG = _gf_tables()


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator(degree: int) -> list[int]:
    g = [1]
    for i in range(degree):
        nxt = [0] * (len(g) + 1)
        factor = _GF_EXP[i]
        for j, coeff in enumerate(g):
            nxt[j] ^= coeff
            nxt[j + 1] ^= _gf_mul(coeff, factor)
        g = nxt
    return g


def _rs_encode(data: list[int], ec_len: int) -> list[int]:
    gen = _rs_generator(ec_len)
    rem = [0] * ec_len
    for byte in data:
        factor = byte ^ rem[0]
        rem = rem[1:] + [0]
        for i in range(ec_len):
            rem[i] ^= _gf_mul(gen[i + 1], factor)
    return rem


def _qr_matrix(payload_str: str) -> list[list[int]]:
    raw = payload_str.encode("utf-8")
    ver = next((v for v, (cap, _, _, _) in _QR_V_M.items() if len(raw) + 2 <= cap), 0)
    if ver == 0:
        raise ValueError(f"QR URL too long ({len(raw)} bytes; max 106 bytes)")
    data_cap, ec_per_blk, num_blks, aligns = _QR_V_M[ver]

    # Encode Byte-mode bit stream (mode=0100, 8-bit length)
    bits: list[int] = [0, 1, 0, 0]
    for shift in range(7, -1, -1):
        bits.append((len(raw) >> shift) & 1)
    for b in raw:
        for shift in range(7, -1, -1):
            bits.append((b >> shift) & 1)
    max_bits = data_cap * 8
    bits.extend([0] * min(4, max_bits - len(bits)))
    while len(bits) % 8 != 0:
        bits.append(0)
    codewords = [
        sum(bits[i + k] << (7 - k) for k in range(8)) for i in range(0, len(bits), 8)
    ]
    pad_seq = (0xEC, 0x11)
    idx = 0
    while len(codewords) < data_cap:
        codewords.append(pad_seq[idx % 2])
        idx += 1

    # Split blocks & compute Reed-Solomon EC codewords
    blk_len = data_cap // num_blks
    data_blocks = [codewords[i * blk_len : (i + 1) * blk_len] for i in range(num_blks)]
    ec_blocks = [_rs_encode(blk, ec_per_blk) for blk in data_blocks]

    interleaved: list[int] = []
    for col in range(blk_len):
        for b in range(num_blks):
            interleaved.append(data_blocks[b][col])
    for col in range(ec_per_blk):
        for b in range(num_blks):
            interleaved.append(ec_blocks[b][col])

    stream_bits: list[int] = []
    for cw in interleaved:
        for shift in range(7, -1, -1):
            stream_bits.append((cw >> shift) & 1)
    # Remainder bits (7 for V2..V6, 0 for V1)
    if ver >= 2:
        stream_bits.extend([0] * 7)

    size = 17 + 4 * ver
    grid: list[list[int | None]] = [[None] * size for _ in range(size)]
    is_func = [[False] * size for _ in range(size)]

    def set_fn(r: int, c: int, val: int) -> None:
        grid[r][c] = val
        is_func[r][c] = True

    def place_finder(top: int, left: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = top + dr, left + dc
                if 0 <= r < size and 0 <= c < size:
                    if 0 <= dr <= 6 and 0 <= dc <= 6:
                        on = (
                            dr in (0, 6)
                            or dc in (0, 6)
                            or (2 <= dr <= 4 and 2 <= dc <= 4)
                        )
                        set_fn(r, c, 1 if on else 0)
                    else:
                        set_fn(r, c, 0)

    place_finder(0, 0)
    place_finder(0, size - 7)
    place_finder(size - 7, 0)

    # Alignment patterns
    for ar in aligns:
        for ac in aligns:
            if (ar == 6 and ac == 6) or (ar == 6 and ac == size - 7) or (ar == size - 7 and ac == 6):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    on = max(abs(dr), abs(dc)) in (0, 2)
                    set_fn(ar + dr, ac + dc, 1 if on else 0)

    # Timing patterns & dark module
    for i in range(8, size - 8):
        if not is_func[6][i]:
            set_fn(6, i, 1 if i % 2 == 0 else 0)
        if not is_func[i][6]:
            set_fn(i, 6, 1 if i % 2 == 0 else 0)
    set_fn(size - 8, 8, 1)

    # Reserve format info slots
    for i in range(9):
        if i != 6:
            if not is_func[8][i]:
                set_fn(8, i, 0)
            if not is_func[i][8]:
                set_fn(i, 8, 0)
    for i in range(8):
        set_fn(8, size - 1 - i, 0)
        if i < 7:
            set_fn(size - 1 - i, 8, 0)

    # Zigzag data placement
    bit_i = 0
    upward = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not is_func[r][c]:
                    grid[r][c] = stream_bits[bit_i] if bit_i < len(stream_bits) else 0
                    bit_i += 1
        upward = not upward
        col -= 2

    def write_format(mat: list[list[int]], mask_id: int) -> None:
        # ECC Level M = 00
        fmt_data = (0b00 << 3) | mask_id
        rem = fmt_data << 10
        for shift in range(4, -1, -1):
            if rem & (1 << (shift + 10)):
                rem ^= 0x537 << shift
        fmt = ((fmt_data << 10) | rem) ^ 0x5412
        fbits = [(fmt >> i) & 1 for i in range(15)]  # LSB..MSB

        coords_a = [
            (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
            (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),
        ]
        for idx_f, (r, c) in enumerate(coords_a):
            mat[r][c] = fbits[14 - idx_f]
        for idx_f in range(7):
            mat[size - 1 - idx_f][8] = fbits[14 - idx_f]
        for idx_f in range(7, 15):
            mat[8][size - 15 + idx_f] = fbits[14 - idx_f]

    def mask_fn(mask_id: int, r: int, c: int) -> bool:
        if mask_id == 0:
            return (r + c) % 2 == 0
        if mask_id == 1:
            return r % 2 == 0
        if mask_id == 2:
            return c % 3 == 0
        if mask_id == 3:
            return (r + c) % 3 == 0
        if mask_id == 4:
            return (r // 2 + c // 3) % 2 == 0
        if mask_id == 5:
            return (r * c) % 2 + (r * c) % 3 == 0
        if mask_id == 6:
            return ((r * c) % 2 + (r * c) % 3) % 2 == 0
        return ((r + c) % 2 + (r * c) % 3) % 2 == 0

    def penalty(mat: list[list[int]]) -> int:
        score = 0
        for r in range(size):
            run = 1
            for c in range(1, size):
                if mat[r][c] == mat[r][c - 1]:
                    run += 1
                    if run == 5:
                        score += 3
                    elif run > 5:
                        score += 1
                else:
                    run = 1
        for c in range(size):
            run = 1
            for r in range(1, size):
                if mat[r][c] == mat[r - 1][c]:
                    run += 1
                    if run == 5:
                        score += 3
                    elif run > 5:
                        score += 1
                else:
                    run = 1
        for r in range(size - 1):
            for c in range(size - 1):
                v = mat[r][c]
                if v == mat[r][c + 1] == mat[r + 1][c] == mat[r + 1][c + 1]:
                    score += 3
        return score

    best_mat: list[list[int]] | None = None
    best_pen = 10**9
    for mid in range(8):
        cand = [[int(grid[r][c] or 0) for c in range(size)] for r in range(size)]
        for r in range(size):
            for c in range(size):
                if not is_func[r][c] and mask_fn(mid, r, c):
                    cand[r][c] ^= 1
        write_format(cand, mid)
        p = penalty(cand)
        if p < best_pen:
            best_pen = p
            best_mat = cand

    assert best_mat is not None
    return best_mat


def make_qr_svg(
    url: str,
    *,
    pixel_size: int = 108,
    dark_color: str = "#091122",
    bg_color: str | None = "#ffffff",
) -> str:
    mat = _qr_matrix(url)
    n = len(mat)
    quiet = 2 if bg_color else 0
    total = n + 2 * quiet
    rects: list[str] = []
    for r, row in enumerate(mat):
        for c, val in enumerate(row):
            if val:
                rects.append(f'<rect x="{c + quiet}" y="{r + quiet}" width="1" height="1"/>')
    inner = "".join(rects)
    bg_rect = f'<rect width="{total}" height="{total}" rx="2.2" fill="{bg_color}"/>' if bg_color else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {total}" '
        f'width="{pixel_size}" height="{pixel_size}" shape-rendering="crispEdges" aria-label="GitHub QR">'
        f"{bg_rect}"
        f'<g fill="{dark_color}">{inner}</g>'
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# Color Themes (Dark & White/Light)
# ---------------------------------------------------------------------------

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "page_bg": "#070d1a",
        "canvas_bg": "linear-gradient(155deg, #070e1e 0%, #0d1b36 52%, #081529 100%)",
        "text_primary": "#f8fafc",
        "text_title": "#ffffff",
        "text_secondary": "#cbd5e1",
        "text_muted": "#94a3b8",
        "title_hl": "#38bdf8",
        "brand_text": "#7dd3fc",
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
        "cta_bg": "rgba(15, 23, 42, 0.88)",
        "cta_border": "rgba(56, 189, 248, 0.36)",
        "repo_url_color": "#38bdf8",
        "qr_card_border": "rgba(255, 255, 255, 0.25)",
    },
    "light": {
        "page_bg": "#ffffff",
        "canvas_bg": "linear-gradient(160deg, #ffffff 0%, #f8fafc 58%, #f1f5f9 100%)",
        "text_primary": "#0f172a",
        "text_title": "#091122",
        "text_secondary": "#334155",
        "text_muted": "#64748b",
        "title_hl": "#0284c7",
        "brand_text": "#0284c7",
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
        "cta_bg": "#ffffff",
        "cta_border": "#93c5fd",
        "repo_url_color": "#0284c7",
        "qr_card_border": "#cbd5e1",
    },
}


def esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def load_logo_data_uri(logo_file: str) -> str:
    path = LOGOS_DIR / logo_file
    if not path.is_file():
        raise FileNotFoundError(f"Missing logo file: {path}")
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    mime = "image/svg+xml" if path.suffix.lower() == ".svg" else "image/png"
    return f"data:{mime};base64,{b64}"


def render_poster_html(
    meta: dict[str, Any],
    loc: dict[str, Any],
    theme_name: str,
) -> str:
    t = THEMES[theme_name]
    w = int(meta.get("width_px", 900))
    h = int(meta.get("height_px", 1200))
    repo_short = str(meta.get("repo_short", "github.com/ktwu01/ai-benchmark-book"))
    qr_url = str(meta.get("qr_url", "https://github.com/ktwu01/ai-benchmark-book"))
    qr_bg = "#ffffff" if theme_name == "dark" else None
    qr_size = 108 if theme_name == "dark" else 104
    qr_svg = make_qr_svg(qr_url, pixel_size=qr_size, bg_color=qr_bg)

    is_zh = loc.get("html_lang", "").startswith("zh")
    title_margin = "-11px" if str(loc.get("title_prefix", "")).startswith("《") else "0px"
    title_size = "38px" if is_zh else "40px"
    title_stroke = "0.9px" if is_zh else "0.25px"

    readers_logos_html: list[str] = []
    for item in meta.get("readers_logos", []):
        uri = load_logo_data_uri(item["file"])
        h_px = int(item.get("height_px", 18))
        alt = esc(item.get("alt", item["file"]))
        readers_logos_html.append(
            f'<img src="{uri}" alt="{alt}" style="height:{h_px}px; width:auto; display:block;" />'
        )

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
    padding: 23px 36px 20px 36px;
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

  /* Clean Header (No clutter pills or version numbers) */
  .header {{
    display: flex;
    flex-direction: column;
  }}
  .book-title {{
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", Arial, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", sans-serif;
    font-size: {title_size};
    font-weight: 900;
    -webkit-text-stroke: {title_stroke} {t['text_title']};
    paint-order: stroke fill;
    line-height: 1.18;
    color: {t['text_title']};
    letter-spacing: 0.005em;
    margin-left: {title_margin};
    white-space: nowrap;
  }}
  .book-title .hl {{
    color: {t['title_hl']};
    -webkit-text-stroke: 0.25px {t['title_hl']};
    paint-order: stroke fill;
  }}
  .book-sub-primary {{
    margin-top: 5px;
    font-size: 14.6px;
    color: {t['text_primary']};
    font-weight: 600;
    white-space: nowrap;
  }}
  .book-sub-secondary {{
    margin-top: 2.5px;
    font-size: 11.4px;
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
    padding: 11px 15px;
  }}
  .section-label {{
    font-size: 12px;
    font-weight: 700;
    color: {t['section_heading']};
    letter-spacing: 0.02em;
    margin-bottom: 8px;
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
    gap: 7px 12px;
  }}
  .bench-card {{
    width: 392px;
    height: 75px;
    background: {t['card_bg']};
    border: 1px solid {t['card_border']};
    border-left: 3.5px solid {t['accent_sky']};
    border-radius: 9px;
    padding: 7px 10.5px;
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
    margin-bottom: 3.5px;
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
    margin-top: 8px;
    padding: 7px 11px;
    border-radius: 9px;
    background: {t['quote_bg']};
    border: 1px solid {t['quote_border']};
    font-size: 11.2px;
    color: {t['quote_text']};
    line-height: 1.4;
  }}
  .quote-strip strong {{
    color: {t['quote_lead']};
  }}

  /* Viewed or Used by Researchers Strip (Official SVG Logos on Crisp White Pill) */
  .readers-block {{
    width: 828px;
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .readers-caption {{
    font-size: 10.6px;
    font-weight: 700;
    color: {t['text_muted']};
    letter-spacing: 0.03em;
    white-space: nowrap;
  }}
  .readers-strip {{
    width: 828px;
    height: 38px;
    background: #ffffff;
    border: 1px solid {t['panel_border']};
    border-radius: 10px;
    padding: 0 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}

  /* Section 2: 4 Quantitative Callouts */
  .stats-row {{
    display: flex;
    gap: 10px;
    width: 828px;
  }}
  .stat-box {{
    width: 199.5px;
    height: 88px;
    background: {t['panel_bg']};
    border: 1px solid {t['panel_border']};
    border-radius: 12px;
    padding: 8.5px 11px;
  }}
  .stat-num {{
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 18px;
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
    line-height: 1.34;
    color: {t['text_secondary']};
  }}

  /* Section 3: BFE 1.1 L0-L12 4-Band Ladder */
  .band-list {{
    display: flex;
    flex-direction: column;
    gap: 5.5px;
  }}
  .band-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 5.5px 11px;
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
    margin-top: 8px;
    display: flex;
    flex-wrap: wrap;
    gap: 5.5px;
  }}
  .pillar-chip {{
    font-size: 10.3px;
    font-weight: 500;
    color: {t['chip_text']};
    background: {t['chip_bg']};
    border: 1px solid {t['chip_border']};
    padding: 3px 8.5px;
    border-radius: 5px;
    white-space: nowrap;
  }}

  /* Bottom Footer Row: Author/Domain Box on Left + Standalone Unframed Large GitHub QR on Right */
  .footer-row {{
    width: 828px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 22px;
  }}
  .cta-bar {{
    flex: 1;
    height: 104px;
    background: {t['cta_bg']};
    border: 1.5px solid {t['cta_border']};
    border-radius: 14px;
    padding: 10px 20px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 4px;
  }}
  .author-line {{
    font-size: 13px;
    font-weight: 700;
    color: {t['text_primary']};
    white-space: nowrap;
  }}
  .author-line .dot {{
    color: {t['text_muted']};
    margin: 0 7px;
  }}
  .author-line .org {{
    color: {t['brand_text']};
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-weight: 700;
  }}
  .repo-url {{
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 21px;
    font-weight: 800;
    color: {t['repo_url_color']};
    letter-spacing: -0.01em;
    white-space: nowrap;
  }}
  .cta-hint {{
    font-size: 11.2px;
    color: {t['text_secondary']};
    white-space: nowrap;
  }}
  .qr-standalone {{
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .qr-standalone svg {{
    display: block;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="accent-bar"></div>

    <div class="header">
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

    <div class="readers-block">
      <div class="readers-caption">{esc(loc['readers_label'])}</div>
      <div class="readers-strip">
        {''.join(readers_logos_html)}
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

    <div class="footer-row">
      <div class="cta-bar">
        <div class="author-line">{esc(loc['author_name'])}<span class="dot">·</span><span class="org">{esc(loc['author_affil'])}</span></div>
        <div class="repo-url">{esc(repo_short)}</div>
        <div class="cta-hint">{esc(loc['cta_hint'])}</div>
      </div>
      <div class="qr-standalone">{qr_svg}</div>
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

    chrome_bin = find_chrome_binary()
    if chrome_bin:
        chrome_profile = BUILD_DIR / "chrome-headless-profile"
        chrome_profile.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                chrome_bin,
                "--headless=new",
                f"--user-data-dir={chrome_profile}",
                "--no-first-run",
                "--no-default-browser-check",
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
        "--qr-url",
        default=None,
        help="Optional override for the QR code target URL.",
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
    if args.qr_url:
        meta["qr_url"] = args.qr_url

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
