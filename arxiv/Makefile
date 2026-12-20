# Makefile for Understanding AI Benchmarks (arXiv LaTeX Monograph & AutoTeX Package)

PYTHON ?= python3
BUILD_SCRIPT := ../scripts/build_arxiv.py
PDF := AI-Benchmark-Book-arXiv.pdf
TARBALL := arxiv-submission.tar.gz
ZIP := arxiv-submission.zip

.PHONY: all pdf tar zip verify clean

all: verify

pdf:
	$(PYTHON) $(BUILD_SCRIPT)

tar:
	$(PYTHON) $(BUILD_SCRIPT)

zip:
	$(PYTHON) $(BUILD_SCRIPT) --verify-tarball

verify:
	$(PYTHON) $(BUILD_SCRIPT) --verify-tarball

clean:
	rm -f *.aux *.log *.out *.toc *.blg *.lof *.lot *.fls *.fdb_latexmk *.synctex.gz main.pdf $(TARBALL) $(ZIP)
