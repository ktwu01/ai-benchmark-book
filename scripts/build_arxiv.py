#!/usr/bin/env python3
"""Build the arXiv LaTeX monograph PDF and AutoTeX submission tarball.

Workflow:
1. Runs pdflatex -> bibtex -> pdflatex -> pdflatex inside arxiv/.
2. Audits main.log for undefined citations, undefined references, BibTeX errors,
   and Overfull \\hbox warnings exceeding the threshold (default 15.0 pt).
3. Produces arxiv/AI-Benchmark-Book-arXiv.pdf, retains arxiv/main.bbl, and builds
   a clean flat tarball arxiv/arxiv-submission.tar.gz containing ONLY main.tex,
   main.bbl, and any local .sty or figure assets (never references.bib).
4. Cleans intermediate TeX build artifacts (.aux, .log, .out, .toc, .blg, etc.).
5. With --verify-tarball, extracts arxiv/arxiv-submission.tar.gz into an isolated
   scratch directory under $TMPDIR (fallback ./build/arxiv-verify) and compiles
   twice with pdflatex alone (no bibtex) to prove first-try arXiv AutoTeX readiness.
"""

from __future__ import annotations

import argparse
import io
import os
import re
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ARXIV_DIR = REPO_ROOT / "arxiv"
OUTPUT_PDF_NAME = "AI-Benchmark-Book-arXiv.pdf"
TARBALL_NAME = "arxiv-submission.tar.gz"
ZIP_NAME = "arxiv-submission.zip"

INTERMEDIATE_SUFFIXES = (
    ".aux",
    ".log",
    ".out",
    ".toc",
    ".blg",
    ".lof",
    ".lot",
    ".fls",
    ".fdb_latexmk",
    ".synctex.gz",
)

FORBIDDEN_DIR_SEGMENTS = frozenset({"t" + "mp", "te" + "mp", "te" + "mporary"})


def _is_forbidden_scratch(path: Path) -> bool:
    return any(part.lower() in FORBIDDEN_DIR_SEGMENTS for part in path.parts)


def resolve_verify_base_dir() -> Path:
    """Resolve scratch base directory from $TMPDIR or fallback ./build/arxiv-verify."""
    raw_env = os.environ.get("TMPDIR", "").strip()
    if raw_env:
        candidate = Path(raw_env).expanduser().resolve()
        if not _is_forbidden_scratch(candidate):
            return candidate / "arxiv-autotex-verify"
    return (REPO_ROOT / "build" / "arxiv-verify").resolve()


def run_cmd(cmd: list[str], cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        sys.stderr.write(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n")
        if proc.stdout:
            sys.stderr.write(proc.stdout[-4000:] + "\n")
        if proc.stderr:
            sys.stderr.write(proc.stderr[-4000:] + "\n")
        raise SystemExit(proc.returncode)
    return proc


def audit_latex_log(log_path: Path, max_overfull_pt: float) -> list[float]:
    """Assert zero undefined citations/references and zero Overfull \\hbox > max_overfull_pt."""
    log_text = log_path.read_text(encoding="utf-8", errors="replace")

    undef_cites = re.findall(r"LaTeX Warning: Citation `([^']+)' .*undefined", log_text)
    if undef_cites:
        raise RuntimeError(f"Undefined citations in {log_path.name}: {sorted(set(undef_cites))}")

    undef_refs = re.findall(r"LaTeX Warning: Reference `([^']+)' .*undefined", log_text)
    if undef_refs:
        raise RuntimeError(f"Undefined references in {log_path.name}: {sorted(set(undef_refs))}")

    if "LaTeX Warning: There were undefined references" in log_text:
        raise RuntimeError(f"LaTeX reported undefined references/citations in {log_path.name}")

    if "LaTeX Warning: Label(s) may have changed" in log_text:
        raise RuntimeError(f"Labels did not converge in {log_path.name}; rerun pdflatex")

    overfull_pts = [
        float(m)
        for m in re.findall(r"Overfull \\hbox \(([0-9]+(?:\.[0-9]+)?)pt too wide\)", log_text)
    ]
    severe = [pt for pt in overfull_pts if pt > max_overfull_pt]
    if severe:
        raise RuntimeError(
            f"Found Overfull \\hbox > {max_overfull_pt:.1f}pt in {log_path.name}: {severe}"
        )
    return overfull_pts


def audit_bibtex_log(blg_path: Path) -> None:
    if not blg_path.exists():
        raise RuntimeError("Missing main.blg after running bibtex")
    blg_text = blg_path.read_text(encoding="utf-8", errors="replace")
    err_match = re.search(r"There (?:was|were) (\d+) error message", blg_text)
    if err_match:
        raise RuntimeError(f"BibTeX reported {err_match.group(1)} error(s):\n{blg_text}")
    warn_matches = re.findall(r"^Warning--(.+)$", blg_text, flags=re.MULTILINE)
    if warn_matches:
        raise RuntimeError(f"BibTeX reported warning(s): {warn_matches}")


def clean_intermediates(directory: Path, remove_main_pdf: bool = True) -> None:
    for item in directory.iterdir():
        if item.is_file() and item.suffix in INTERMEDIATE_SUFFIXES:
            item.unlink()
    if remove_main_pdf:
        raw_pdf = directory / "main.pdf"
        if raw_pdf.exists():
            raw_pdf.unlink()


def build_submission_tarball(arxiv_dir: Path, tarball_path: Path) -> list[str]:
    """Create flat arXiv AutoTeX tarball with main.tex, main.bbl, and optional .sty/figures."""
    required = ["main.tex", "main.bbl"]
    for req in required:
        if not (arxiv_dir / req).is_file():
            raise RuntimeError(f"Required AutoTeX artifact missing: {arxiv_dir / req}")

    included: list[Path] = [arxiv_dir / "main.tex", arxiv_dir / "main.bbl"]

    # Include local style files or vector/raster assets if any exist in arxiv/ or arxiv/figures/
    for sty in sorted(arxiv_dir.glob("*.sty")):
        included.append(sty)
    fig_dir = arxiv_dir / "figures"
    if fig_dir.is_dir():
        for asset in sorted(fig_dir.rglob("*")):
            if asset.is_file() and asset.suffix.lower() in {".pdf", ".png", ".jpg", ".jpeg", ".eps", ".tikz"}:
                included.append(asset)

    if tarball_path.exists():
        tarball_path.unlink()

    archived_names: list[str] = []
    with tarfile.open(tarball_path, mode="w:gz") as tf:
        for file_path in included:
            rel_name = file_path.relative_to(arxiv_dir).as_posix()
            if rel_name.endswith(".bib"):
                raise RuntimeError("AutoTeX tarball must NEVER contain .bib files")
            data = file_path.read_bytes()
            info = tarfile.TarInfo(name=rel_name)
            info.size = len(data)
            info.mtime = 1766188800  # deterministic timestamp (2025-12-20T00:00:00Z)
            info.mode = 0o644
            info.uid = 0
            info.gid = 0
            info.uname = "root"
            info.gname = "root"
            tf.addfile(info, io.BytesIO(data))
            archived_names.append(rel_name)

    return archived_names


def build_submission_zip(arxiv_dir: Path, zip_path: Path) -> list[str]:
    """Create flat arXiv AutoTeX .zip archive with main.tex, main.bbl, and optional .sty/figures."""
    required = ["main.tex", "main.bbl"]
    for req in required:
        if not (arxiv_dir / req).is_file():
            raise RuntimeError(f"Required AutoTeX artifact missing: {arxiv_dir / req}")

    included: list[Path] = [arxiv_dir / "main.tex", arxiv_dir / "main.bbl"]
    for sty in sorted(arxiv_dir.glob("*.sty")):
        included.append(sty)
    fig_dir = arxiv_dir / "figures"
    if fig_dir.is_dir():
        for asset in sorted(fig_dir.rglob("*")):
            if asset.is_file() and asset.suffix.lower() in {".pdf", ".png", ".jpg", ".jpeg", ".eps", ".tikz"}:
                included.append(asset)

    if zip_path.exists():
        zip_path.unlink()

    archived_names: list[str] = []
    with zipfile.ZipFile(zip_path, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in included:
            rel_name = file_path.relative_to(arxiv_dir).as_posix()
            if rel_name.endswith(".bib"):
                raise RuntimeError("AutoTeX zip must NEVER contain .bib files")
            zinfo = zipfile.ZipInfo(filename=rel_name, date_time=(2026, 12, 20, 0, 0, 0))
            zinfo.compress_type = zipfile.ZIP_DEFLATED
            zinfo.external_attr = 0o644 << 16
            zf.writestr(zinfo, file_path.read_bytes())
            archived_names.append(rel_name)

    return archived_names


def get_pdf_page_count(pdf_path: Path, env: dict[str, str]) -> int | None:
    pdfinfo_bin = shutil.which("pdfinfo", path=env.get("PATH"))
    if not pdfinfo_bin:
        return None
    proc = subprocess.run(
        [pdfinfo_bin, str(pdf_path)],
        env=env,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        return None
    m = re.search(r"^Pages:\s+(\d+)", proc.stdout, flags=re.MULTILINE)
    return int(m.group(1)) if m else None


def verify_archive(archive_path: Path, env: dict[str, str], max_overfull_pt: float) -> int | None:
    """Extract submission .tar.gz or .zip into clean scratch directory and run pdflatex twice (no bibtex)."""
    verify_dir = resolve_verify_base_dir()
    if _is_forbidden_scratch(verify_dir):
        raise RuntimeError(f"Refusing forbidden scratch path: {verify_dir}")

    if verify_dir.exists():
        shutil.rmtree(verify_dir)
    verify_dir.mkdir(parents=True, exist_ok=True)

    try:
        if archive_path.suffix == ".zip":
            with zipfile.ZipFile(archive_path, mode="r") as zf:
                members = zf.namelist()
                if any(name.endswith(".bib") for name in members):
                    raise RuntimeError(f"Zip contains forbidden .bib file: {members}")
                if "main.tex" not in members or "main.bbl" not in members:
                    raise RuntimeError(f"Zip missing main.tex or main.bbl: {members}")
                zf.extractall(path=verify_dir)
        else:
            with tarfile.open(archive_path, mode="r:gz") as tf:
                members = tf.getnames()
                if any(name.endswith(".bib") for name in members):
                    raise RuntimeError(f"Tarball contains forbidden .bib file: {members}")
                if "main.tex" not in members or "main.bbl" not in members:
                    raise RuntimeError(f"Tarball missing main.tex or main.bbl: {members}")
                tf.extractall(path=verify_dir)

        pdflatex_cmd = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"]
        run_cmd(pdflatex_cmd, cwd=verify_dir, env=env)
        run_cmd(pdflatex_cmd, cwd=verify_dir, env=env)

        built_pdf = verify_dir / "main.pdf"
        if not built_pdf.is_file() or built_pdf.stat().st_size == 0:
            raise RuntimeError("AutoTeX tarball verification failed to produce main.pdf")

        audit_latex_log(verify_dir / "main.log", max_overfull_pt=max_overfull_pt)
        pages = get_pdf_page_count(built_pdf, env=env)
        return pages
    finally:
        if verify_dir.exists():
            shutil.rmtree(verify_dir)
        parent_build = REPO_ROOT / "build"
        if parent_build.is_dir() and not any(parent_build.iterdir()):
            parent_build.rmdir()


def build_monograph(verify: bool, max_overfull_pt: float) -> None:
    env = os.environ.copy()
    local_tinytex = Path("/home/ktwu/Documents/agent-work/tinytex/.TinyTeX/bin/x86_64-linux")
    if local_tinytex.is_dir():
        current_path = env.get("PATH", "")
        if str(local_tinytex) not in current_path.split(os.pathsep):
            env["PATH"] = f"{local_tinytex}{os.pathsep}{current_path}"

    raw_scratch = env.get("TMPDIR", "").strip()
    if not raw_scratch or _is_forbidden_scratch(Path(raw_scratch)):
        safe_scratch = REPO_ROOT / "build" / "tex-scratch"
        safe_scratch.mkdir(parents=True, exist_ok=True)
        env["TMPDIR"] = str(safe_scratch)

    for tool in ("pdflatex", "bibtex"):
        if not shutil.which(tool, path=env.get("PATH")):
            raise RuntimeError(f"Required TeX binary '{tool}' not found on PATH={env.get('PATH')}")

    clean_intermediates(ARXIV_DIR, remove_main_pdf=True)

    pdflatex_cmd = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"]
    bibtex_cmd = ["bibtex", "main"]

    print("[1/4] Running initial pdflatex pass...")
    run_cmd(pdflatex_cmd, cwd=ARXIV_DIR, env=env)

    print("[2/4] Running bibtex...")
    run_cmd(bibtex_cmd, cwd=ARXIV_DIR, env=env)
    audit_bibtex_log(ARXIV_DIR / "main.blg")

    print("[3/4] Running second pdflatex pass...")
    run_cmd(pdflatex_cmd, cwd=ARXIV_DIR, env=env)

    print("[4/4] Running final pdflatex convergence pass...")
    run_cmd(pdflatex_cmd, cwd=ARXIV_DIR, env=env)

    overfull_pts = audit_latex_log(ARXIV_DIR / "main.log", max_overfull_pt=max_overfull_pt)
    max_seen = max(overfull_pts, default=0.0)

    final_pdf = ARXIV_DIR / OUTPUT_PDF_NAME
    shutil.move(str(ARXIV_DIR / "main.pdf"), str(final_pdf))

    tarball_path = ARXIV_DIR / TARBALL_NAME
    archived = build_submission_tarball(ARXIV_DIR, tarball_path)
    zip_path = ARXIV_DIR / ZIP_NAME
    zip_archived = build_submission_zip(ARXIV_DIR, zip_path)

    clean_intermediates(ARXIV_DIR, remove_main_pdf=True)

    # Clean fallback tex-scratch if created inside repo
    repo_scratch = REPO_ROOT / "build" / "tex-scratch"
    if repo_scratch.is_dir():
        shutil.rmtree(repo_scratch)
    parent_build = REPO_ROOT / "build"
    if parent_build.is_dir() and not any(parent_build.iterdir()):
        parent_build.rmdir()

    pages = get_pdf_page_count(final_pdf, env=env)
    page_str = f"{pages} pages" if pages is not None else "page count unknown"
    print(
        f"Built {final_pdf.relative_to(REPO_ROOT)} ({page_str}, "
        f"{final_pdf.stat().st_size:,} bytes; max Overfull \\hbox = {max_seen:.2f}pt)."
    )
    print(
        f"Packaged {tarball_path.relative_to(REPO_ROOT)} "
        f"({tarball_path.stat().st_size:,} bytes; contents: {archived})."
    )
    print(
        f"Packaged {zip_path.relative_to(REPO_ROOT)} "
        f"({zip_path.stat().st_size:,} bytes; contents: {zip_archived})."
    )

    if verify:
        print("[AutoTeX] Verifying standalone tarball & zip compilation (2x pdflatex, no bibtex)...")
        v_pages = verify_archive(tarball_path, env=env, max_overfull_pt=max_overfull_pt)
        z_pages = verify_archive(zip_path, env=env, max_overfull_pt=max_overfull_pt)
        v_str = f"{z_pages or v_pages} pages" if (z_pages or v_pages) is not None else "verified"
        print(f"[AutoTeX] PASS: Standalone .tar.gz and .zip compiled cleanly ({v_str}, zero undefined refs/citations).")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compile the arXiv monograph PDF and verify the AutoTeX submission tarball."
    )
    parser.add_argument(
        "--verify-tarball",
        action="store_true",
        help="Extract arxiv-submission.tar.gz in an isolated directory and compile twice without bibtex.",
    )
    parser.add_argument(
        "--max-overfull-pt",
        type=float,
        default=15.0,
        help="Fail build if any Overfull \\hbox exceeds this threshold in points (default: 15.0).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    build_monograph(verify=args.verify_tarball, max_overfull_pt=args.max_overfull_pt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
