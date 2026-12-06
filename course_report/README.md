# Course project report (CSE 8803, Fall 2026)

This folder is the concise report prepared for submission as the course project's final report. It is one of three
separate documents. The other two are not modified by anything here:

| Document | Where | Purpose |
|---|---|---|
| Original report, archived before the rewrite | `report_archive/2026-12-06_pre_rewrite/` (tag `report-archive-pre-rewrite-2026-12-06`); the live copy `report/` on this branch is the same version | Record of the report as it stood on 6 December |
| Comprehensive technical report (72 pages) | `manuscript/` on branch `manuscript-rewrite` | Internal reference: full research history, every analysis, derivations |
| **Course report (this folder)** | `course_report/` on branch `redesign-a21` | What is intended for submission |

## Files

- `main.tex`: the preamble and document. The main text is in `sections/`, and the supplement, which follows the references
  in the same PDF, is in `supplement/`.
- `references.bib`: the bibliography. Every entry was checked against Crossref or the publisher; see the commit history.
- `figures/`: the figures as PDF (used by LaTeX) and PNG (preview). `figures/MANIFEST.md` lists each panel's source
  files and the numbers it shows.
- `scripts/make_figures.py`: rebuilds every figure from saved result files. It reads results only and fits no models.
- `main.pdf`: the compiled report.
- `neurips_2026.sty`: the NeurIPS 2026 style, used in preprint mode with a course footer.

## Build

```
cd course_report
/opt/miniconda3/envs/pns/bin/python scripts/make_figures.py   # optional; figures are committed
latexmk -pdf main.tex
```

## Provenance

Every number in the report comes from a saved result file. The claims register, `CLAIMS.md`, states each claim at the
strength the report uses. The specifications, gates and result notes behind each analysis are in `AMENDMENTS.md`
(empirical) and `METHODS_STUDY.md` (simulations). Supplement A of the report maps each analysis to its identifier
(P1 to P3, A1 to A44) and its status.
