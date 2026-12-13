# Roadmap — Unemployment Analysis in India

## Overview

Phase-by-phase build plan derived from Section 15.2 of `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md`. Each phase has explicit deliverables, verification gates, and persistent progress tracking.

## Phases

- [x] **Phase 0: Dataset Audit** — Download, profile, and compare Dataset A and Dataset B; produce standalone Dataset B addendum (`dataset_selection_addendum.md`) and approved Dataset B monthly track
- [x] **Phase 1: Project Scaffold** — Python 3.12 `.venv` via `uv`, `requirements.txt`, `pyproject.toml`, `src/unemployment_eda/` package layout, `config.py`, `.gitignore`, Jupyter kernel, and `README.md` skeleton
- [x] **Phase 2: Data Pipeline & Chronological Split** — Banner-aware loader, schema mapping, cleaning with `'India'` vs state separation, validation, harmonization/rural-urban gate, 68-month 80/20 split (`54/14`), and synthetic unit tests
- [x] **Phase 3: Analytical Layer** — `M_Total` national/state trends, independent weighted `M_Rural + M_Urban` validation, rankings, COVID comparison (`50` Pre-COVID vs `18` COVID months), correlation, summary tables, and tests
- [x] **Phase 4: Visualisation & EDA Notebook** — Consistent Matplotlib/Seaborn charts (`01`–`07` across 68 months) and full narrated `notebooks/02_unemployment_eda.ipynb`
- [x] **Phase 5: QA, Graphify & Handover** — Fresh-kernel execution, full test verification, Ponytail & statistical review, Graphify architecture check, and final `README.md`

## Phase Details

### Phase 0: Dataset Audit
**Goal:** Produce an evidence-led comparison of Dataset A and Dataset B and lock the canonical data strategy before writing analytical code.
**Depends on:** None
**Requirements:** AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-06
**Success Criteria** (what must be TRUE):
  1. Both Dataset A and Dataset B are downloaded intact under `data/raw/` with zero manual edits.
  2. `scripts/audit_datasets.py` and `notebooks/01_dataset_audit.ipynb` execute cleanly from a fresh run.
  3. `outputs/reports/dataset_audit.md`, `outputs/reports/dataset_audit.json`, and `outputs/tables/dataset_schema_summary.csv` document exact shapes, dtypes, missingness, duplicates, date ranges, region coverage, overlap discrepancies, and licence/source info.
  4. User reviews and approves the canonical dataset strategy before Phase 1 begins.
**Plans:**
- [x] 00-01: Download both Kaggle datasets, inspect raw files, build audit script & notebook, and generate audit reports.
- [x] 00-02: Re-evaluate Dataset B monthly files as standalone primary source and publish `outputs/reports/dataset_selection_addendum.md`.

### Phase 1: Project Scaffold
**Goal:** Establish a reproducible Python 3.12 `.venv`, clean package skeleton under `src/unemployment_eda/`, and centralized configuration.
**Depends on:** Phase 0 approval
**Requirements:** SCF-01, SCF-02, SCF-03
**Success Criteria** (what must be TRUE):
  1. `.venv` uses Python 3.12 with lightweight pinned dependencies from `requirements.txt` and registered Jupyter kernel.
  2. `import unemployment_eda` and `config.py` resolve project-relative paths cleanly without hard-coded local paths.
  3. `git status` shows no raw data, `.venv`, or secret tokens.
**Plans:**
- [x] 01-01: Update project specification & AGENTS.md, provision Python 3.12 `.venv` via `uv`, scaffold `src/unemployment_eda/`, register kernel, and verify scaffold tests.

### Phase 2: Data Pipeline & Chronological Split
**Goal:** Implement ingestion, schema normalization, cleaning, diagnostics, source compatibility checking, leakage-safe chronological 80/20 splitting, and unit tests.
**Depends on:** Phase 1
**Requirements:** DAT-01, DAT-02, DAT-03, DAT-04, DAT-05, DAT-06, DAT-07
**Success Criteria** (what must be TRUE):
  1. Cleaning removes empty rows/exact duplicates, parses day-first dates, and coerces numerics without zero-filling or mutating input DataFrames.
  2. Validator reports schema, range, null, and exact vs logical-key duplicates accurately.
  3. Chronological 80/20 split partitions sorted unique months without shuffling, keeps all rows of a month together, saves `data/processed/train.csv` and `test.csv` plus split summary/report, and rejects invalid dates or `<2` unique months.
  4. All synthetic-data `pytest` tests for cleaning, validation, harmonization, and splitting pass.
**Plans:**
- [x] 02-01: Implement `src/unemployment_eda/data/` modules, generate processed datasets & chronological `54/14` split reports, pass 19 synthetic `pytest` tests, and verify Python 3.12 Jupyter kernel.

### Phase 3: Analytical Layer
**Goal:** Implement labour-force-weighted aggregations, state rankings, time series, Pre-COVID vs COVID/lockdown comparisons, correlation analysis, and CSV table exports using the full cleaned dataset.
**Depends on:** Phase 2
**Requirements:** ANA-01, ANA-02, ANA-03, ANA-04, ANA-05, ANA-06
**Success Criteria** (what must be TRUE):
  1. Weighted state-month and all-India monthly rates avoid unweighted mean bias and handle 100%/missing values without `inf`.
  2. All summary CSVs export cleanly to `outputs/tables/`.
  3. Aggregation and COVID comparison `pytest` unit tests pass.
**Plans:**
- [x] 03-01: Implement `src/unemployment_eda/analysis/` and `reporting/summaries.py`, export 12 Phase 3 CSV tables and `analysis_report.md`, and pass 29 synthetic `pytest` tests.

### Phase 4: Visualisation & EDA Notebook
**Goal:** Produce publication-clean charts and a complete, educational `notebooks/02_unemployment_eda.ipynb` with data-driven Markdown interpretations after every major chart.
**Depends on:** Phase 3
**Requirements:** VIZ-01, VIZ-02, VIZ-03
**Success Criteria** (what must be TRUE):
  1. Required PNG charts `01`–`05` and optional `06` (`06_rural_urban_trend.png`) save cleanly at high DPI under `outputs/figures/`.
  2. `notebooks/02_unemployment_eda.ipynb` displays 80/20 split metadata while running all EDA charts and COVID comparisons on the full cleaned dataset.
  3. Every numerical claim matches executed DataFrames and every chart has a Markdown interpretation.
**Plans:**
- [x] 04-01: Implement `src/unemployment_eda/visualization/`, generate 7 high-DPI PNG charts under `outputs/figures/`, execute `notebooks/02_unemployment_eda.ipynb` from a fresh `unemployment-analysis` kernel, and pass 31 synthetic `pytest` tests.

### Phase 5: QA, Graphify & Handover
**Goal:** Verify full reproducibility, test suite health, architectural cleanliness, and GitHub-ready documentation.
**Depends on:** Phase 4
**Requirements:** QAS-01, QAS-02, QAS-03, QAS-04
**Success Criteria** (what must be TRUE):
  1. Both notebooks execute top-to-bottom from a fresh `.venv` kernel with zero errors.
  2. `pytest -q` passes completely.
  3. Graphify knowledge graph indexes `src/`, `scripts/`, `tests/`, and docs (excluding `data/raw/`) cleanly, and Ponytail + statistical QA checks pass.
  4. `README.md` documents verified setup, findings, split metrics, limitations, and attribution.
**Plans:**
- [x] 05-01: Complete independent code audit, fix Chart 5 median precision (`6.680% vs 8.145%`), document upstream Seaborn warning, build Graphify graph (`367` nodes, `878` edges), verify `11/11` raw SHA-256 checksums, re-run `31` pytest tests & fresh-kernel EDA notebook, update `README.md`, and write `final_qa_report.md` + `project_handover.md`.

## Progress

| Phase | Plans Complete | Status | Completed |
|---|---|---|---|
| 0. Dataset Audit | 2/2 | Complete (Approved) | 2026-11-28 |
| 1. Project Scaffold | 1/1 | Complete | 2026-11-28 |
| 2. Data Pipeline & Chronological Split | 1/1 | Complete | 2026-11-28 |
| 3. Analytical Layer | 1/1 | Complete | 2026-11-28 |
| 4. Visualisation & EDA Notebook | 1/1 | Complete | 2026-11-28 |
| 5. QA, Graphify & Handover | 1/1 | Complete | 2026-11-28 |
