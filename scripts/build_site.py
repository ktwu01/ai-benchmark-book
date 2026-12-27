#!/usr/bin/env python3
"""Multi-language MkDocs Material web book builder for ai-benchmark-book.

Modeled on `bojieli/ai-agent-book`:
  1. Reads `i18n/languages.json` and detects all active languages (those whose
     `chapters_dir` exists and contains `*.md` chapters).
  2. Stages localized Markdown chapters into `_web/docs/<locale>/`, stripping
     GitHub-only nav bars, converting GitHub `[!TIP]`/`[!NOTE]` alerts into
     MkDocs Material admonitions, protecting USD currency `$` signs for
     `pymdownx.arithmatex` + MathJax 3, injecting localized vector SVG diagrams
     (`01-`, `02-`, `03-`, `10-`, `11-`), and rewriting relative repository links.
  3. Generates localized `index.md` landing pages (from `README.md` /
     `docs/zh-CN/README.md`) and a dedicated `pdfs.md` (**PDF & arXiv Editions**)
     page per language with download cards and an interactive embedded PDF viewer.
  4. Dynamically populates the localized `nav` (supporting 12, 14, or N chapters)
     and invokes `mkdocs build --strict -d _site`.
"""

from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

# Allow importing shared manifest, SVG, math-scanner, and CLI helpers from build_pdf.py
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_pdf import (  # noqa: E402
    ROOT,
    find_cli_cmd,
    get_active_languages,
    load_i18n_manifest,
    render_chapter_svg,
    replace_inline_math,
    strip_github_nav,
)
from site_seo import (  # noqa: E402
    build_editions_citation_markdown,
    enrich_built_site_seo,
)

ALERT_TYPE_MAP: dict[str, str] = {
    "NOTE": "note",
    "TIP": "tip",
    "IMPORTANT": "important",
    "WARNING": "warning",
    "CAUTION": "danger",
}


# ---------------------------------------------------------------------------
# Markdown Transformations for MkDocs Material + MathJax 3
# ---------------------------------------------------------------------------


def extract_h1_title(md_text: str, fallback: str) -> str:
    """Extract the first H1 (`# ...`) heading text from a Markdown document."""
    cleaned = strip_github_nav(md_text)
    in_fence = False
    for line in cleaned.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence and s.startswith("# "):
            # Strip backticks for cleaner sidebar nav labels while keeping text exact
            return s[2:].strip().replace("`", "")
    return fallback


def convert_github_alerts(lines: list[str]) -> list[str]:
    """Convert GitHub `> [!TIP]` / `> [!NOTE]` blockquotes into MkDocs `!!! tip` admonitions."""
    out: list[str] = []
    i = 0
    n = len(lines)
    in_fence = False

    while i < n:
        line = lines[i]
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            out.append(line)
            i += 1
            continue

        if not in_fence and s.startswith(">"):
            m = re.match(r"^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", s, re.IGNORECASE)
            if m:
                kind = ALERT_TYPE_MAP[m.group(1).upper()]
                inline_title = m.group(2).strip()
                i += 1
                body: list[str] = []
                while i < n and lines[i].strip().startswith(">"):
                    body.append(re.sub(r"^>\s?", "", lines[i].strip()))
                    i += 1
                # If first body line is bold-only `**Title**`, promote it to admonition title
                title = inline_title
                if not title and body:
                    m_bold = re.match(r"^\*\*([^*]+)\*\*\s*$", body[0].strip())
                    if m_bold:
                        title = m_bold.group(1).strip()
                        body = body[1:]
                header = f'!!! {kind} "{title}"' if title else f"!!! {kind}"
                out.append(header)
                for b in body:
                    out.append(f"    {b}" if b else "")
                out.append("")
                continue

        out.append(line)
        i += 1
    return out


def _protect_currency_in_line(line: str) -> str:
    """Escape USD currency `$` signs outside inline code & valid `$math$` spans."""
    tokens: list[str] = []

    def stash(fragment: str) -> str:
        idx = len(tokens)
        tokens.append(fragment)
        return f"\x00STASH{idx}\x00"

    # 1. Stash inline code spans (`...` or ``...``)
    line = re.sub(r"(`+)(.+?)\1", lambda m: stash(m.group(0)), line)

    # 2. Stash inline $$...$$ spans if any exist on a line
    line = re.sub(r"\$\$(.+?)\$\$", lambda m: stash(m.group(0)), line)

    # 3. Stash valid inline $math$ spans using build_pdf.py's currency-aware scanner
    line = replace_inline_math(line, lambda expr: stash(f"${expr}$"))

    # 4. Any remaining unescaped `$` is a currency symbol (e.g. $105–$234, $200/task) -> escape as \$
    line = re.sub(r"(?<!\\)\$", r"\\$", line)

    for idx in range(len(tokens) - 1, -1, -1):
        line = line.replace(f"\x00STASH{idx}\x00", tokens[idx])
    return line


def normalize_math_and_currency(lines: list[str]) -> list[str]:
    """Normalize indented list `$$...$$` blocks and escape currency `$` for `pymdownx.arithmatex`."""
    out: list[str] = []
    in_fence = False
    in_display_math = False

    for line in lines:
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue

        if s == "$$":
            in_display_math = not in_display_math
            out.append(line)
            continue
        if in_display_math:
            out.append(line)
            continue

        # Single-line display math (top-level or indented inside list items)
        m_disp = re.match(r"^(\s*)\$\$(.+)\$\$\s*$", line)
        if m_disp and len(s) > 4:
            indent = m_disp.group(1)
            expr = m_disp.group(2).strip()
            if indent:
                # Inside list item: Python-Markdown needs blank line + 4-space block indent
                if out and out[-1].strip():
                    out.append("")
                out.append(f"    $$\n    {expr}\n    $$")
                out.append("")
            else:
                if out and out[-1].strip():
                    out.append("")
                out.append(f"$$\n{expr}\n$$")
                out.append("")
            continue

        out.append(_protect_currency_in_line(line))
    return out


def inject_web_svg(lines: list[str], svg_html: str | None) -> list[str]:
    """Inject localized vector SVG diagram right after the first `## ` heading."""
    if not svg_html:
        return lines
    # Left-align raw HTML lines so Python-Markdown never mistakes 4+ spaces for a code block
    compact_svg = "\n".join(line.lstrip() for line in svg_html.strip().splitlines())
    out: list[str] = []
    in_fence = False
    injected = False
    for line in lines:
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
        out.append(line)
        if not in_fence and not injected and s.startswith("## "):
            out.append("")
            out.append(compact_svg)
            out.append("")
            injected = True
    if not injected and out:
        out.insert(1, f"\n{compact_svg}\n")
    return out


def rewrite_markdown_links(
    md_text: str,
    *,
    source_path: Path,
    root: Path,
    lang_code: str,
    lang_cfg: dict[str, Any],
    manifest: dict[str, Any],
    active_codes: set[str],
    staged_pdfs: set[str],
) -> str:
    """Rewrite relative Markdown links so staged MkDocs files pass `--strict` with zero warnings."""
    repo_url = manifest["repo_url"].rstrip("/")
    site_url = manifest["site_url"].rstrip("/") + "/"
    default_code = manifest["default_language"]
    default_chapters_dir = (root / manifest["languages"][default_code]["chapters_dir"]).resolve()
    cur_chapters_dir = (root / lang_cfg["chapters_dir"]).resolve()
    arxiv_rel = manifest.get("arxiv_pdf", "arxiv/AI-Benchmark-Book-arXiv.pdf")
    arxiv_pub = manifest.get("arxiv_public_pdf", "AI-Benchmark-Book-arXiv.pdf")

    readme_to_locale: dict[Path, str] = {}
    pdf_names: set[str] = {arxiv_pub}
    chapters_dirs_to_locale: dict[Path, str] = {}
    for code, cfg in manifest["languages"].items():
        readme_to_locale[(root / cfg["readme"]).resolve()] = code
        chapters_dirs_to_locale[(root / cfg["chapters_dir"]).resolve()] = code
        pdf_names.add(Path(cfg["pdf"]).name)

    out_lines: list[str] = []
    in_fence = False

    for line in md_text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            out_lines.append(line)
            continue
        if in_fence:
            out_lines.append(line)
            continue

        # Stash inline code spans so `[x](y)` inside backticks is never modified
        code_tokens: list[str] = []

        def stash_code(m: re.Match[str]) -> str:
            idx = len(code_tokens)
            code_tokens.append(m.group(0))
            return f"\x00CODE{idx}\x00"

        work = re.sub(r"(`+)(.+?)\1", stash_code, line)

        def repl_link(m: re.Match[str]) -> str:
            bang, label, raw_target = m.group(1), m.group(2), m.group(3).strip()
            # Ignore external URLs, anchors, data URIs
            if raw_target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                return m.group(0)

            # Separate optional title `url "title"`
            title_suffix = ""
            url_part = raw_target
            m_title = re.match(r'^(\S+)(\s+"[^"]*")$', raw_target)
            if m_title:
                url_part, title_suffix = m_title.group(1), m_title.group(2)

            frag = ""
            if "#" in url_part:
                path_str, frag_part = url_part.split("#", 1)
                frag = f"#{frag_part}"
            else:
                path_str = url_part

            if not path_str:
                return m.group(0)

            if path_str == "pdfs.md":
                return f"{bang}[{label}](pdfs.md{frag}{title_suffix})"

            resolved = (source_path.parent / path_str).resolve()

            # 1. Link to a chapter .md in current or default chapters_dir -> local `<slug>.md`
            if resolved.suffix == ".md" and resolved.parent in (cur_chapters_dir, default_chapters_dir):
                return f"{bang}[{label}]({resolved.name}{frag}{title_suffix})"

            # 2. Link to another language's chapter
            if resolved.suffix == ".md" and resolved.parent in chapters_dirs_to_locale:
                target_locale = chapters_dirs_to_locale[resolved.parent]
                slug = resolved.stem
                if target_locale in active_codes:
                    prefix = "" if target_locale == default_code else f"{target_locale}/"
                    return f"{bang}[{label}]({site_url}{prefix}{slug}/{frag}{title_suffix})"

            # 3. Link to a language README
            if resolved in readme_to_locale:
                target_locale = readme_to_locale[resolved]
                if target_locale == lang_code:
                    return f"{bang}[{label}](index.md{frag}{title_suffix})"
                if target_locale in active_codes:
                    prefix = "" if target_locale == default_code else f"{target_locale}/"
                    return f"{bang}[{label}]({site_url}{prefix}{frag}{title_suffix})"

            # 4. Link to a book or arXiv PDF
            rel_to_root: str | None = None
            try:
                rel_to_root = resolved.relative_to(root.resolve()).as_posix()
            except ValueError:
                rel_to_root = None

            if rel_to_root == arxiv_rel or Path(path_str).name in pdf_names:
                pdf_file = arxiv_pub if rel_to_root == arxiv_rel else Path(path_str).name
                if pdf_file in staged_pdfs:
                    return f"{bang}[{label}]({pdf_file}{frag}{title_suffix})"
                return f"{bang}[{label}](pdfs.md{title_suffix})"

            # 5. Link to any other existing file or folder inside the repo -> GitHub URL
            if rel_to_root is not None and resolved.exists():
                kind = "tree" if resolved.is_dir() else "blob"
                return f"{bang}[{label}]({repo_url}/{kind}/main/{rel_to_root}{frag}{title_suffix})"

            return m.group(0)

        work = re.sub(r"(!?)\[((?:!\[[^\]]*\]\([^)]+\)|[^\]]*))\]\(([^)]+)\)", repl_link, work)

        for idx in range(len(code_tokens) - 1, -1, -1):
            work = work.replace(f"\x00CODE{idx}\x00", code_tokens[idx])
        out_lines.append(work)

    return "\n".join(out_lines) + "\n"


# ---------------------------------------------------------------------------
# PDF & arXiv Editions Page (`pdfs.md`) Generator
# ---------------------------------------------------------------------------


def _pdf_meta_badge(pdf_path: Path) -> str:
    size_kb = pdf_path.stat().st_size / 1024.0
    size_str = f"{size_kb / 1024.0:.2f} MB" if size_kb >= 1024 else f"{size_kb:.0f} KB"
    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo:
        try:
            info = subprocess.check_output([pdfinfo, str(pdf_path)], text=True)
            m = re.search(r"Pages:\s+(\d+)", info)
            if m:
                return f"{pdf_path.name} · {m.group(1)} pages · {size_str}"
        except subprocess.CalledProcessError:
            pass
    return f"{pdf_path.name} · {size_str}"


def generate_pdfs_page(
    lang_code: str,
    lang_cfg: dict[str, Any],
    manifest: dict[str, Any],
    staged_pdf_paths: dict[str, Path],
) -> str:
    """Render the localized `pdfs.md` page with download cards & interactive PDF viewer."""
    web = lang_cfg["web"]
    cards_copy = web["editions_cards"]
    arxiv_pub = manifest.get("arxiv_public_pdf", "AI-Benchmark-Book-arXiv.pdf")

    edition_specs: list[tuple[str, str, str]] = [
        ("AI-Benchmark-Book.pdf", cards_copy["en_title"], cards_copy["en_desc"]),
        ("AI-Benchmark-Book-zh-CN.pdf", cards_copy["zh_title"], cards_copy["zh_desc"]),
        (arxiv_pub, cards_copy["arxiv_title"], cards_copy["arxiv_desc"]),
    ]
    # Append any future configured locale PDFs not already listed
    seen_files = {item[0] for item in edition_specs}
    for code, cfg in manifest["languages"].items():
        pname = Path(cfg["pdf"]).name
        if pname not in seen_files and pname in staged_pdf_paths:
            edition_specs.append((pname, f"{cfg['name']} ({pname})", cfg["book"]["full_title"]))
            seen_files.add(pname)

    available_editions = [
        (fname, title, desc, staged_pdf_paths[fname])
        for fname, title, desc in edition_specs
        if fname in staged_pdf_paths
    ]

    lines: list[str] = [
        f"# {web['editions_title']}",
        "",
        web["editions_intro"],
        "",
    ]

    if not available_editions:
        lines.append("> Run `python3 scripts/build_pdf.py --lang all` to compile the PDF editions.")
        return "\n".join(lines) + "\n"

    # Prefer the current language's own PDF as default preview, else first available
    preferred_pdf = Path(lang_cfg["pdf"]).name
    default_pdf = (
        preferred_pdf
        if preferred_pdf in staged_pdf_paths
        else available_editions[0][0]
    )

    lines.append('<div class="edition-grid">')
    for fname, title, desc, ppath in available_editions:
        meta = html.escape(_pdf_meta_badge(ppath))
        dl_label = html.escape(web["download_btn"])
        open_label = html.escape(web["open_btn"])
        lines.extend(
            [
                '<div class="edition-card">',
                "<div>",
                f"<h3>{html.escape(title)}</h3>",
                f"<p>{html.escape(desc)}</p>",
                "</div>",
                f'<div class="edition-meta">{meta}</div>',
                '<div class="edition-actions">',
                f'<a class="edition-btn primary" href="../{fname}" download>{dl_label}</a>',
                f'<a class="edition-btn" href="../{fname}" target="_blank" rel="noopener">{open_label}</a>',
                "</div>",
                "</div>",
            ]
        )
    lines.append("</div>")
    lines.append("")
    lines.append(f"## {web['preview_heading']}")
    lines.append("")

    if len(available_editions) > 1:
        lines.append('<div class="pdf-switcher-bar">')
        lines.append(f"<span><strong>{html.escape(web['select_edition'])}</strong></span>")
        for fname, _title, _desc, _ppath in available_editions:
            active_cls = "pdf-tab-btn active" if fname == default_pdf else "pdf-tab-btn"
            lines.append(
                f'<button type="button" class="{active_cls}" '
                f'onclick="document.getElementById(\'book-pdf-viewer\').src=\'../{fname}#view=FitH\';'
                f'document.querySelectorAll(\'.pdf-tab-btn\').forEach(b=>b.classList.remove(\'active\'));'
                f'this.classList.add(\'active\');">{html.escape(fname)}</button>'
            )
        lines.append("</div>")

    lines.extend(
        [
            '<div class="pdf-viewer-shell">',
            f'<iframe id="book-pdf-viewer" src="../{default_pdf}#view=FitH" '
            f'title="{html.escape(web["editions_title"])}"></iframe>',
            "</div>",
            build_editions_citation_markdown(lang_code),
            "",
        ]
    )
    return "\n".join(lines)


def _synthesize_fallback_index(
    lang_cfg: dict[str, Any],
    chapter_entries: list[tuple[str, str]],
) -> str:
    """Fallback localized homepage if `chapters_dir` exists before `readme` is authored."""
    book = lang_cfg["book"]
    web = lang_cfg["web"]
    lines = [
        f"# {book['full_title']}",
        "",
        f"*{book['subtitle']}*",
        "",
        f"- **[{web['editions_nav']}](pdfs.md)**",
        "",
        f"## {web['chapters_nav']}",
        "",
    ]
    for fname, title in chapter_entries:
        lines.append(f"- [{title}]({fname})")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Staging & MkDocs Build Driver
# ---------------------------------------------------------------------------


def stage_and_build_site(
    *,
    root: Path = ROOT,
    manifest_path: Path | None = None,
    site_dir: Path | None = None,
    staging_dir: Path | None = None,
) -> Path:
    root = root.resolve()
    mpath = (manifest_path or (root / "i18n" / "languages.json")).resolve()
    manifest = load_i18n_manifest(mpath)
    default_code = manifest["default_language"]
    default_cfg = manifest["languages"][default_code]

    active_langs = get_active_languages(root, manifest)
    if not active_langs:
        raise RuntimeError(f"No active languages with chapters found in {root}")
    active_codes = {code for code, _ in active_langs}

    web_root = (staging_dir or (root / "_web")).resolve()
    docs_root = web_root / "docs"
    out_site_dir = (site_dir or (root / "_site")).resolve()

    if web_root.exists():
        shutil.rmtree(web_root)
    docs_root.mkdir(parents=True, exist_ok=True)

    # 1. Stage shared extras/ assets (`extra.css`, `mathjax.js`)
    extras_src = root / "extras"
    extras_dst = docs_root / "extras"
    extras_dst.mkdir(parents=True, exist_ok=True)
    for asset_name in ("extra.css", "mathjax.js"):
        src_asset = extras_src / asset_name
        if not src_asset.is_file():
            raise RuntimeError(f"Missing required web asset: {src_asset}")
        shutil.copy2(src_asset, extras_dst / asset_name)

    # 2. Stage all available PDFs (`AI-Benchmark-Book.pdf`, `AI-Benchmark-Book-zh-CN.pdf`, `AI-Benchmark-Book-arXiv.pdf`)
    staged_pdf_paths: dict[str, Path] = {}
    for _code, cfg in manifest["languages"].items():
        src_pdf = root / cfg["pdf"]
        if src_pdf.is_file():
            dst_name = Path(cfg["pdf"]).name
            dst_pdf = docs_root / dst_name
            shutil.copy2(src_pdf, dst_pdf)
            staged_pdf_paths[dst_name] = dst_pdf

    arxiv_pub_name = manifest.get("arxiv_public_pdf", "AI-Benchmark-Book-arXiv.pdf")
    for candidate in (
        root / manifest.get("arxiv_pdf", "arxiv/AI-Benchmark-Book-arXiv.pdf"),
        root / arxiv_pub_name,
    ):
        if candidate.is_file():
            dst_arxiv = docs_root / arxiv_pub_name
            shutil.copy2(candidate, dst_arxiv)
            staged_pdf_paths[arxiv_pub_name] = dst_arxiv
            break

    staged_pdf_names = set(staged_pdf_paths.keys())

    # 3. Stage each active language into `_web/docs/<locale>/` and assemble its dynamic `nav`
    i18n_lang_configs: list[dict[str, Any]] = []
    alternate_entries: list[dict[str, str]] = []
    chapters_by_lang: dict[str, list[tuple[str, str]]] = {}

    for lang_code, lang_cfg in active_langs:
        locale_dir = docs_root / lang_code
        locale_dir.mkdir(parents=True, exist_ok=True)
        chapters_src_dir = root / lang_cfg["chapters_dir"]
        chapter_files = sorted(chapters_src_dir.glob("*.md"))
        if len(chapter_files) < 12:
            raise RuntimeError(
                f"[{lang_code}] Expected >= 12 chapters in {chapters_src_dir}, found {len(chapter_files)}"
            )

        chapter_nav_items: list[dict[str, str]] = []
        chapter_entries: list[tuple[str, str]] = []

        for ch_path in chapter_files:
            raw_md = ch_path.read_text(encoding="utf-8")
            title = extract_h1_title(raw_md, ch_path.stem)
            cleaned = strip_github_nav(raw_md)
            lines = cleaned.splitlines()
            lines = convert_github_alerts(lines)
            lines = normalize_math_and_currency(lines)
            svg_html = render_chapter_svg(ch_path.name, lang_cfg, default_cfg)
            lines = inject_web_svg(lines, svg_html)
            staged_md = rewrite_markdown_links(
                "\n".join(lines),
                source_path=ch_path,
                root=root,
                lang_code=lang_code,
                lang_cfg=lang_cfg,
                manifest=manifest,
                active_codes=active_codes,
                staged_pdfs=staged_pdf_names,
            )
            (locale_dir / ch_path.name).write_text(staged_md, encoding="utf-8")
            chapter_nav_items.append({title: ch_path.name})
            chapter_entries.append((ch_path.name, title))

        # Localized `index.md` from `README.md` or `docs/<locale>/README.md`
        readme_path = root / lang_cfg["readme"]
        if readme_path.is_file():
            raw_readme = readme_path.read_text(encoding="utf-8")
            r_lines = strip_github_nav(raw_readme).splitlines()
            r_lines = convert_github_alerts(r_lines)
            r_lines = normalize_math_and_currency(r_lines)
            index_md = rewrite_markdown_links(
                "\n".join(r_lines),
                source_path=readme_path,
                root=root,
                lang_code=lang_code,
                lang_cfg=lang_cfg,
                manifest=manifest,
                active_codes=active_codes,
                staged_pdfs=staged_pdf_names,
            )
            if "pdfs.md" not in index_md:
                editions_label = lang_cfg["web"]["editions_nav"]
                index_md = (
                    index_md.rstrip()
                    + f"\n\n---\n\n**[{editions_label} →](pdfs.md)**\n"
                )
        else:
            index_md = _synthesize_fallback_index(lang_cfg, chapter_entries)

        (locale_dir / "index.md").write_text(index_md, encoding="utf-8")
        chapters_by_lang[lang_code] = chapter_entries

        # Localized `pdfs.md` (PDF & arXiv Editions)
        pdfs_md = generate_pdfs_page(lang_code, lang_cfg, manifest, staged_pdf_paths)
        (locale_dir / "pdfs.md").write_text(pdfs_md, encoding="utf-8")

        web_cfg = lang_cfg["web"]
        is_default = lang_code == default_code
        localized_nav: list[Any] = [
            {web_cfg["home_nav"]: "index.md"},
            {web_cfg["chapters_nav"]: chapter_nav_items},
            {web_cfg["editions_nav"]: "pdfs.md"},
        ]

        i18n_entry: dict[str, Any] = {
            "locale": lang_code,
            "default": is_default,
            "name": lang_cfg["name"],
            "build": True,
            "site_name": web_cfg["site_name"],
            "site_description": web_cfg["site_description"],
            "theme": {"language": lang_cfg.get("material_language", lang_code)},
            "nav": localized_nav,
        }
        i18n_lang_configs.append(i18n_entry)
        alternate_entries.append(
            {
                "name": lang_cfg["name"],
                "link": "./" if is_default else f"{lang_code}/",
                "lang": lang_code,
            }
        )

    # 4. Load base `mkdocs.yml`, inject staged paths, active i18n languages, nav, and switcher
    base_mkdocs_path = root / "mkdocs.yml"
    cfg_data = yaml.safe_load(base_mkdocs_path.read_text(encoding="utf-8"))
    cfg_data["docs_dir"] = str(docs_root)
    cfg_data["site_dir"] = str(out_site_dir)

    # Top-level nav defaults to default language's nav
    default_i18n = next(
        (item for item in i18n_lang_configs if item["default"]),
        i18n_lang_configs[0],
    )
    cfg_data["nav"] = default_i18n["nav"]

    # Update i18n plugin languages list
    plugins_list = cfg_data.get("plugins", [])
    for plugin_item in plugins_list:
        if isinstance(plugin_item, dict) and "i18n" in plugin_item:
            plugin_item["i18n"]["languages"] = i18n_lang_configs
            break

    # Show globe language switcher whenever >= 2 active languages exist (or configure configured alternates)
    extra = cfg_data.setdefault("extra", {})
    if len(alternate_entries) >= 2:
        extra["alternate"] = alternate_entries
    else:
        # Keep globe switcher ready; with 1 active language point solely to active language
        extra["alternate"] = alternate_entries

    staged_mkdocs_yml = web_root / "mkdocs.yml"
    staged_mkdocs_yml.write_text(
        yaml.safe_dump(cfg_data, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    mkdocs_cmd = find_cli_cmd("mkdocs")
    env = {**os.environ, "NO_MKDOCS_2_WARNING": "1"}
    subprocess.run(
        [*mkdocs_cmd, "build", "-f", str(staged_mkdocs_yml), "--strict", "-d", str(out_site_dir)],
        check=True,
        env=env,
    )

    (out_site_dir / "clarity.js").write_bytes(Path(__file__).with_name("clarity.js").read_bytes())
    (out_site_dir / ".nojekyll").touch()
    cname = str(manifest.get("cname", "")).strip()
    if cname:
        (out_site_dir / "CNAME").write_text(f"{cname}\n", encoding="utf-8")

    # 5. Enrich built HTML pages with Google Scholar citation_* tags, hreflang,
    #    OpenGraph / X cards, Schema.org JSON-LD, robots.txt, llms.txt, and sitemap.xml
    enrich_built_site_seo(
        root=root,
        site_dir=out_site_dir,
        manifest=manifest,
        active_langs=active_langs,
        chapters_by_lang=chapters_by_lang,
        staged_pdf_names=staged_pdf_names,
    )
    print(
        f"Built MkDocs site -> {out_site_dir} "
        f"(languages: {', '.join(code for code, _ in active_langs)}; "
        f"PDFs: {', '.join(sorted(staged_pdf_names)) or 'none'})"
    )
    return out_site_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Stage and build the multi-language MkDocs site.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root directory.")
    parser.add_argument("--manifest", type=Path, default=None, help="Path to i18n/languages.json.")
    parser.add_argument("--site-dir", type=Path, default=None, help="Output _site directory.")
    parser.add_argument("--staging-dir", type=Path, default=None, help="Staging _web directory.")
    args = parser.parse_args(argv)

    stage_and_build_site(
        root=args.root,
        manifest_path=args.manifest,
        site_dir=args.site_dir,
        staging_dir=args.staging_dir,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
