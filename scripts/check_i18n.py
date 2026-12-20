#!/usr/bin/env python3
"""Multi-language parity, link, math-delimiter, and terminology checker.

Pure Python 3.10+ standard library (zero third-party dependencies).

Checks:
  1. `i18n/languages.json` schema & localized diagram completeness (`01`, `02`, `03`, `10`, `11`).
  2. Across all active languages (those whose `chapters_dir` exists on disk):
     - Exact 1-to-1 chapter filename parity with the default (`en`) chapter set.
     - Valid non-empty H1 (`# ...`) heading in every chapter and localized README.
     - Zero broken relative Markdown links in chapters, localized READMEs, and `docs/i18n-guide.md`.
     - Balanced `$$` and `$` LaTeX math delimiters (accounting for USD currency tokens).
  3. Simplified Chinese (`zh-CN`) Benchmark Radar terminology contract:
     - Zero occurrences of `"基准"` outside George Box's famous phrase `"所有基准都是错的"`.
     - Arabic numerals preserved (no fullwidth digits `０-９`, no Chinese chapter/band
       ordinals like `第一章` or `第一档`, and exact preservation of comma-grouped counts
       like `33,735` and decimal percentages like `74.0%` from paired English chapters).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_pdf import (  # noqa: E402
    ROOT,
    load_i18n_manifest,
    replace_inline_math,
    strip_github_nav,
)

REQUIRED_DIAGRAM_KEYS = ("01", "02", "03", "10", "11")
ALLOWED_BOX_PHRASE = "所有基准都是错的"

# Valid standalone USD currency token (e.g. $20B, $200/task, $105–$234, $0.001, $1,000)
_VALID_CURRENCY_AT_DOLLAR_RE = re.compile(
    r"^\$\d[\d,]*(?:\.\d+)?(?:[KMBTkmbt]\b|\+)?(?=$|[\s/–—\-,，。；：;:.!?)}\]*])(?!\s*[=<>\\^_])"
)
_FULLWIDTH_DIGIT_RE = re.compile(r"[０-９％]")
_ZH_CHAPTER_ORDINAL_RE = re.compile(r"第\s*[零一二三四五六七八九十百]+\s*章")
_ZH_BAND_ORDINAL_RE = re.compile(r"第\s*[一二三四]\s*档")
_COMMA_NUMBER_RE = re.compile(r"\b\d{1,3}(?:,\d{3})+\b")
_DECIMAL_PCT_RE = re.compile(r"\b\d+\.\d+%")


def _iter_non_code_lines(md_text: str) -> list[tuple[int, str]]:
    """Yield `(1-based line_no, line_without_inline_code)` outside fenced code blocks."""
    result: list[tuple[int, str]] = []
    in_fence = False
    for idx, raw_line in enumerate(md_text.splitlines(), start=1):
        if raw_line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        # Replace inline code spans with placeholders of inert text
        scrubbed = re.sub(r"(`+)(.+?)\1", " CODE_SPAN ", raw_line)
        result.append((idx, scrubbed))
    return result


def check_h1_title(md_path: Path, rel_label: str, errors: list[str]) -> None:
    cleaned = strip_github_nav(md_path.read_text(encoding="utf-8"))
    in_fence = False
    for line in cleaned.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence and s.startswith("# "):
            if s[2:].strip():
                return
            errors.append(f"{rel_label}: empty H1 heading '# '")
            return
    errors.append(f"{rel_label}: missing H1 heading ('# Title')")


def check_relative_links(
    md_path: Path,
    rel_label: str,
    root: Path,
    known_pdf_relpaths: set[str],
    errors: list[str],
) -> None:
    text = md_path.read_text(encoding="utf-8")
    for line_no, line in _iter_non_code_lines(text):
        for m in re.finditer(r"(!?)\[((?:!\[[^\]]*\]\([^)]+\)|[^\]]*))\]\(([^)]+)\)", line):
            raw_target = m.group(3).strip()
            if raw_target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            url_part = raw_target.split()[0] if ' "' in raw_target else raw_target
            path_str = url_part.split("#", 1)[0]
            if not path_str:
                continue
            resolved = (md_path.parent / path_str).resolve()
            if resolved.exists():
                continue
            # Allow links to configured output PDFs even before `build_pdf.py` has been run
            try:
                rel_target = resolved.relative_to(root.resolve()).as_posix()
            except ValueError:
                rel_target = ""
            if rel_target in known_pdf_relpaths or Path(path_str).name in known_pdf_relpaths:
                continue
            errors.append(
                f"{rel_label}:{line_no}: broken relative link '{raw_target}' (resolved: {resolved})"
            )


def check_balanced_math(md_path: Path, rel_label: str, errors: list[str]) -> None:
    text = md_path.read_text(encoding="utf-8")
    in_fence = False
    in_display_math = False
    display_open_line = 0

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        s = raw_line.strip()
        if s.startswith("```"):
            if in_display_math:
                errors.append(
                    f"{rel_label}:{display_open_line}: unclosed '$$' display math block before code fence"
                )
                in_display_math = False
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        # Scrub inline code spans
        line = re.sub(r"(`+)(.+?)\1", " CODE_SPAN ", raw_line)
        s_clean = line.strip()

        if s_clean == "$$":
            if not in_display_math:
                in_display_math = True
                display_open_line = line_no
            else:
                in_display_math = False
            continue

        if in_display_math:
            continue

        # Single-line $$...$$
        if "$$" in line:
            dd_count = len(re.findall(r"(?<!\\)\$\$", line))
            if dd_count % 2 != 0:
                errors.append(f"{rel_label}:{line_no}: unbalanced '$$' display math delimiter")
                continue
            line = re.sub(r"(?<!\\)\$\$(.+?)(?<!\\)\$\$", " DISPLAY_MATH ", line)

        # Mask escaped \$ and valid inline $math$ spans
        rem = re.sub(r"\\\$", " ESC_DOLLAR ", line)
        rem = replace_inline_math(rem, lambda _expr: " INLINE_MATH ")

        # Any remaining `$` MUST be a valid USD currency token; otherwise it is an unclosed math `$`!
        pos = 0
        while True:
            idx = rem.find("$", pos)
            if idx == -1:
                break
            tail = rem[idx:]
            if not _VALID_CURRENCY_AT_DOLLAR_RE.match(tail):
                snippet = raw_line.strip()
                if len(snippet) > 90:
                    snippet = snippet[:87] + "..."
                errors.append(
                    f"{rel_label}:{line_no}: unbalanced inline '$' math delimiter in: {snippet}"
                )
                break
            pos = idx + 1

    if in_display_math:
        errors.append(f"{rel_label}:{display_open_line}: unclosed '$$' display math block at end of file")


def check_zh_cn_terminology_text(
    text: str,
    rel_label: str,
    errors: list[str],
    *,
    en_reference_text: str | None = None,
) -> None:
    """Enforce Benchmark Radar's zh-CN terminology & Arabic numeral rules."""
    for line_no, line in _iter_non_code_lines(text):
        # 1. Ban "基准" outside George Box's famous phrase "所有基准都是错的"
        masked = line.replace(ALLOWED_BOX_PHRASE, "")
        if "基准" in masked:
            errors.append(
                f"{rel_label}:{line_no}: forbidden term '基准' (keep 'benchmark' in English; use '基线' for baseline): {line.strip()}"
            )

        # 2. Ban fullwidth digits / percent signs
        if _FULLWIDTH_DIGIT_RE.search(line):
            errors.append(
                f"{rel_label}:{line_no}: fullwidth digits/percent forbidden; keep ASCII Arabic numerals: {line.strip()}"
            )

        # 3. Enforce Arabic chapter & BFE band ordinals (第 1 章, 第 1 档)
        if _ZH_CHAPTER_ORDINAL_RE.search(line):
            errors.append(
                f"{rel_label}:{line_no}: use Arabic chapter numerals ('第 1 章'..'第 13 章'), found: {line.strip()}"
            )
        if _ZH_BAND_ORDINAL_RE.search(line):
            errors.append(
                f"{rel_label}:{line_no}: use Arabic BFE band numerals ('第 1 档'..'第 4 档'), found: {line.strip()}"
            )

    # 4. When paired against an English chapter, ensure Arabic numerals exist and key
    #    comma-grouped counts & decimal percentages are preserved verbatim.
    if en_reference_text is not None:
        zh_non_code = "\n".join(line for _, line in _iter_non_code_lines(text))
        en_non_code = "\n".join(line for _, line in _iter_non_code_lines(en_reference_text))

        if re.search(r"\d", en_non_code) and not re.search(r"\d", zh_non_code):
            errors.append(f"{rel_label}: expected Arabic numerals to be preserved, found none")

        for comma_num in sorted(set(_COMMA_NUMBER_RE.findall(en_non_code))):
            bare = comma_num.replace(",", "")
            if comma_num not in zh_non_code:
                if re.search(rf"\b{re.escape(bare)}\b", zh_non_code):
                    errors.append(
                        f"{rel_label}: thousands comma stripped from '{comma_num}' (found '{bare}')"
                    )
                else:
                    errors.append(
                        f"{rel_label}: missing canonical comma-formatted number '{comma_num}' from paired English chapter"
                    )

        for dec_pct in sorted(set(_DECIMAL_PCT_RE.findall(en_non_code))):
            if dec_pct not in zh_non_code:
                errors.append(
                    f"{rel_label}: missing canonical decimal percentage '{dec_pct}' from paired English chapter"
                )


def _collect_strings(obj: Any) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        out: list[str] = []
        for v in obj.values():
            out.extend(_collect_strings(v))
        return out
    if isinstance(obj, list):
        out = []
        for item in obj:
            out.extend(_collect_strings(item))
        return out
    return []


def run_i18n_checks(
    root: Path = ROOT,
    manifest_path: Path | None = None,
) -> list[str]:
    """Run all i18n parity, link, math, and terminology checks; return list of error messages."""
    root = root.resolve()
    mpath = (manifest_path or (root / "i18n" / "languages.json")).resolve()
    errors: list[str] = []

    if not mpath.is_file():
        return [f"Missing i18n manifest: {mpath}"]

    try:
        manifest = load_i18n_manifest(mpath)
    except json.JSONDecodeError as exc:
        return [f"Invalid JSON in {mpath}: {exc}"]

    default_code = manifest.get("default_language")
    languages = manifest.get("languages", {})
    if not default_code or default_code not in languages:
        return [f"Manifest default_language '{default_code}' is not defined in languages"]

    known_pdf_relpaths: set[str] = {
        manifest.get("arxiv_pdf", "arxiv/AI-Benchmark-Book-arXiv.pdf"),
        manifest.get("arxiv_public_pdf", "AI-Benchmark-Book-arXiv.pdf"),
    }

    # 1. Validate manifest schema & zh-CN manifest strings
    required_lang_fields = ("code", "name", "chapters_dir", "readme", "pdf", "book", "web", "diagrams")
    for code, cfg in languages.items():
        for field in required_lang_fields:
            if field not in cfg:
                errors.append(f"i18n/languages.json [{code}]: missing required field '{field}'")
        known_pdf_relpaths.add(cfg.get("pdf", ""))
        known_pdf_relpaths.add(Path(cfg.get("pdf", "x.pdf")).name)
        diagrams = cfg.get("diagrams", {})
        for dkey in REQUIRED_DIAGRAM_KEYS:
            if dkey not in diagrams or not diagrams[dkey].get("steps"):
                errors.append(f"i18n/languages.json [{code}]: missing diagram definition for prefix '{dkey}'")

        if code == "zh-CN":
            joined = "\n".join(_collect_strings(cfg))
            check_zh_cn_terminology_text(joined, "i18n/languages.json[zh-CN]", errors)

    if errors:
        return errors

    # 2. Load canonical default language chapters
    default_cfg = languages[default_code]
    default_dir = root / default_cfg["chapters_dir"]
    if not default_dir.is_dir():
        return [f"Default language chapters_dir does not exist: {default_dir}"]

    default_files = sorted(p.name for p in default_dir.glob("*.md"))
    if len(default_files) < 12:
        errors.append(
            f"[{default_code}] Expected at least 12 chapter files in {default_cfg['chapters_dir']}/, found {len(default_files)}"
        )
    default_set = set(default_files)
    en_texts: dict[str, str] = {
        fname: (default_dir / fname).read_text(encoding="utf-8") for fname in default_files
    }

    # 3. Check every active language (any configured language whose chapters_dir exists on disk)
    active_codes: list[str] = []
    for code, cfg in languages.items():
        ch_dir = root / cfg["chapters_dir"]
        if not ch_dir.exists():
            # Even if chapters_dir isn't created yet, validate its README if someone started it
            readme_p = root / cfg["readme"]
            if readme_p.is_file():
                rel_r = readme_p.relative_to(root).as_posix()
                check_h1_title(readme_p, rel_r, errors)
                check_relative_links(readme_p, rel_r, root, known_pdf_relpaths, errors)
                check_balanced_math(readme_p, rel_r, errors)
                if code == "zh-CN":
                    check_zh_cn_terminology_text(readme_p.read_text(encoding="utf-8"), rel_r, errors)
            continue

        active_codes.append(code)
        lang_files = sorted(p.name for p in ch_dir.glob("*.md"))
        lang_set = set(lang_files)

        missing = sorted(default_set - lang_set)
        extra = sorted(lang_set - default_set)
        if missing:
            errors.append(
                f"[{code}] Missing {len(missing)} chapter file(s) in {cfg['chapters_dir']}/: {', '.join(missing)}"
            )
        if extra:
            errors.append(
                f"[{code}] Extra unexpected chapter file(s) in {cfg['chapters_dir']}/: {', '.join(extra)}"
            )

        for fname in lang_files:
            fpath = ch_dir / fname
            rel_label = f"{cfg['chapters_dir']}/{fname}"
            check_h1_title(fpath, rel_label, errors)
            check_relative_links(fpath, rel_label, root, known_pdf_relpaths, errors)
            check_balanced_math(fpath, rel_label, errors)

            if code == "zh-CN":
                check_zh_cn_terminology_text(
                    fpath.read_text(encoding="utf-8"),
                    rel_label,
                    errors,
                    en_reference_text=en_texts.get(fname),
                )

        readme_path = root / cfg["readme"]
        if code == default_code and not readme_path.is_file():
            errors.append(f"[{code}] Missing required default README: {cfg['readme']}")
        if readme_path.is_file():
            rel_readme = cfg["readme"]
            check_h1_title(readme_path, rel_readme, errors)
            check_relative_links(readme_path, rel_readme, root, known_pdf_relpaths, errors)
            check_balanced_math(readme_path, rel_readme, errors)
            if code == "zh-CN":
                check_zh_cn_terminology_text(
                    readme_path.read_text(encoding="utf-8"),
                    rel_readme,
                    errors,
                )

    # 4. Also check docs/i18n-guide.md if present
    guide_path = root / "docs" / "i18n-guide.md"
    if guide_path.is_file():
        check_h1_title(guide_path, "docs/i18n-guide.md", errors)
        check_relative_links(guide_path, "docs/i18n-guide.md", root, known_pdf_relpaths, errors)
        check_balanced_math(guide_path, "docs/i18n-guide.md", errors)

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify i18n chapter parity, links, math, and terminology.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root directory.")
    parser.add_argument("--manifest", type=Path, default=None, help="Path to i18n/languages.json.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    manifest_path = (args.manifest or (root / "i18n" / "languages.json")).resolve()
    errors = run_i18n_checks(root=root, manifest_path=manifest_path)

    if errors:
        print(f"i18n check FAILED with {len(errors)} error(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    manifest = load_i18n_manifest(manifest_path)
    active = [
        code
        for code, cfg in manifest["languages"].items()
        if (root / cfg["chapters_dir"]).is_dir() and any((root / cfg["chapters_dir"]).glob("*.md"))
    ]
    print(f"i18n check PASSED (active languages: {', '.join(active)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
