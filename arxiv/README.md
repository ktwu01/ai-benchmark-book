# arXiv LaTeX Monograph & AutoTeX Submission Package

This directory contains the standalone academic monograph source for:

> **Understanding AI Benchmarks: Quantitative Analysis, Capability Taxonomy, and Evaluation Design**  
> **Author:** Koutian Wu (The University of Texas at Austin / Benchmark Radar, `k@benchmark-radar.org`)

## Files

- `main.tex` — Complete single-column academic monograph covering all 14 evaluation topics, vector TikZ figures, `booktabs` empirical census and estimator tables, and Appendix A (`calculations/calc.py` reference).
- `references.bib` — Primary-source verified BibTeX database (including 17-author Benchmark Radar `arXiv:2609.11115` and *Benchmarks' First Exam* `arXiv:2612.02337`).
- `main.bbl` — Pre-compiled `plainnat` bibliography required by arXiv AutoTeX (which runs `pdflatex` without invoking `bibtex`).
- `AI-Benchmark-Book-arXiv.pdf` — Compiled publication-grade PDF monograph.
- `Makefile` — Convenience targets invoking `../scripts/build_arxiv.py`.

## Building and Verifying AutoTeX Compatibility

From the repository root (with a standard TeX Live or TinyTeX `pdflatex` + `bibtex` installation on `PATH`):

```bash
python3 scripts/build_arxiv.py --verify-tarball
```

Or from inside `arxiv/`:

```bash
make verify
```

### What `--verify-tarball` Checks

1. Runs the 4-pass `pdflatex -> bibtex -> pdflatex -> pdflatex` pipeline.
2. Audits `main.blg` and `main.log` to enforce **zero** BibTeX warnings/errors, **zero** undefined citations, **zero** undefined cross-references, and **zero** severe `Overfull \hbox` defects (`> 15.0pt`).
3. Packages both `arxiv/arxiv-submission.zip` and `arxiv/arxiv-submission.tar.gz` containing **only** `main.tex` (with `\pdfoutput=1` on line 2) and `main.bbl` (plus any local `.sty` or `figures/` assets if added in the future, explicitly excluding `references.bib` and `.pdf`).
4. Extracts both `arxiv-submission.zip` and `arxiv-submission.tar.gz` into a clean isolated directory (`$TMPDIR/arxiv-autotex-verify` or `./build/arxiv-verify`) and runs `pdflatex -interaction=nonstopmode -halt-on-error main.tex` twice **without `bibtex`**, proving first-try arXiv AutoTeX upload compatibility.
