# Archived report: the manuscript as it stood before the conceptual rewrite

- **Archived:** 2026-12-06, before any rewrite began.
- **Source commit:** `f7ddbc75758308d0d7e6c6126fc3c77aa1a1a83e` (branch `redesign-a21`). The git tag
  `report-archive-pre-rewrite-2026-12-06` points to the commit that adds this directory.
- **Contents:** a complete copy of `report/` at that commit:
  - `main.tex`, `references.bib`, `neurips_2026.sty`, `Makefile`, `latexmkrc`;
  - `scripts/make_figures.py` and `a21_suggested_main_text.md`;
  - every figure in `figures/`;
  - the compiled PDF as committed (`main_as_committed.pdf`) and the same document rebuilt from this directory
    (`main.pdf`).
- **Figures:** in the live repository `report/figures/` is gitignored (the `figures/` pattern in `.gitignore`), so
  the committed report source alone could not reproduce its figures. Here they are force-added, so this snapshot is
  self-contained.
- **Build:** `cd report_archive/2026-12-06_pre_rewrite && latexmk -pdf main.tex` (MacTeX). It was checked on
  2026-12-06: the build succeeds without the repository's other folders, and its text matches the committed PDF.
- **Policy:** this directory is not to be edited. The rewritten manuscript lives in `manuscript/` on branch
  `manuscript-rewrite`.
