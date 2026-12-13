# Requirements — Unemployment Analysis in India

**Defined:** 2026-11-27
**Source of truth:** `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md`

## Milestone 0: Dataset Audit

- [x] **AUD-01**: Download Dataset A (`gokulrajkmv/unemployment-in-india`) and Dataset B (`ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india`) into separate `data/raw/` folders without altering raw files.
- [x] **AUD-02**: Record Kaggle source URLs, versions, download date, and licence/attribution metadata.
- [x] **AUD-03**: Profile every file (filename, size, shape, column names, dtypes, nulls, empty rows, exact/logical duplicates, date ranges, unique months, regions, area breakdown, numeric stats).
- [x] **AUD-04**: Compare observational grain, frequency, metric definitions, and overlapping months between Dataset A files and Dataset B files.
- [x] **AUD-05**: Generate `outputs/reports/dataset_audit.md`, `outputs/reports/dataset_audit.json`, `outputs/tables/dataset_schema_summary.csv`, `scripts/audit_datasets.py`, and `notebooks/01_dataset_audit.ipynb`.
- [x] **AUD-06**: Answer the 5 acceptance gate questions and document the canonical dataset decision before building the EDA pipeline (initial audit in `dataset_audit.md`; standalone Dataset B re-evaluation in `dataset_selection_addendum.md`).

## Milestone 1: Project Scaffold & Environment

- [x] **SCF-01**: Set up reproducible Python 3.11/3.12 virtual environment (`.venv`) and `requirements.txt` (lightweight EDA stack only).
- [x] **SCF-02**: Create `src/unemployment_eda/` package hierarchy with `config.py` using relative project-root resolution (`COVID_START_DATE = "2020-03-01"` and explicit Dataset B monthly targets `M_Total`, `M_Rural`, `M_Urban`).
- [x] **SCF-03**: Maintain `.gitignore`, `AGENTS.md`, and `README.md` structure without raw data, local absolute paths, or secrets.

## Milestone 2: Data Pipeline & Splitting

- [x] **DAT-01**: Implement `data/loader.py` (`load_csv`, `load_cmie_table` supporting `skiprows=1` banner `.txt` files, `discover_csv_files`) with explicit file loading and no implicit concatenation.
- [x] **DAT-02**: Implement `data/schema.py` (`COLUMN_ALIASES`, `REQUIRED_COLUMNS`, header normalisation, duplicate canonical mapping guard).
- [x] **DAT-03**: Implement `data/cleaning.py` (`clean_unemployment_data` returning cleaned copy + cleaning audit dictionary; day-first date parsing, `month` creation, numeric coercion without zero-fill, empty row & exact duplicate removal, and explicit separation of national `'India'` rows from state rows).
- [x] **DAT-04**: Implement `data/validation.py` (`validate_schema`, `build_quality_report` flagging out-of-range rates, negative counts, blanks, nulls, and exact vs logical-key duplicates without hiding errors).
- [x] **DAT-05**: Implement `data/harmonization.py` (`assess_source_compatibility` checking schema, grain, coverage, regions, units, and overlap tolerance; aligning common state coverage across `M_Rural`/`M_Urban`/`M_Total` while blocking blind merges with Dataset A).
- [x] **DAT-06**: Implement `data/splitting.py` (`chronological_train_test_split` by unique month without shuffling on the `68`-month canonical `M_Total` state-month series: `54` train / `14` test months; save `data/processed/train.csv`, `data/processed/test.csv`, `outputs/tables/train_test_split_summary.csv`, `outputs/reports/train_test_split_report.md`).
- [x] **DAT-07**: Implement `pytest` synthetic-data unit tests covering cleaning, validation, harmonization, `'India'`-separation, and splitting integrity.

## Milestone 3: Analytical Layer

- [x] **ANA-01**: Implement `analysis/aggregation.py` (retaining `M_Total` state/national rows without double aggregation, while deriving labour-force & implied working-age population estimates to validate `Weighted(M_Rural + M_Urban)` vs `M_Total` and `M_Total['India']` vs 27-state weighted sum).
- [x] **ANA-02**: Implement `analysis/regional.py` (`regional_summary`, `top_regions`, data-driven `select_representative_regions` excluding `'India'`, displaying valid-month counts).
- [x] **ANA-03**: Implement `analysis/temporal.py` (`monthly_national_trend` from `M_Total['India']` with provenance documented, `selected_state_trends`).
- [x] **ANA-04**: Implement `analysis/covid_comparison.py` (`add_covid_period_label`, `compare_covid_periods`, `compare_regions_by_period` across `50` Pre-COVID vs `18` COVID-period months with percentage-point & relative changes, plus optional March-transition sensitivity check).
- [x] **ANA-05**: Implement `analysis/correlation.py` (`metric_correlation` for `unemployment_rate`, `estimated_employed`, `labour_participation_rate` on state-month rows excluding `'India'`, plus optional within-state robustness check).
- [x] **ANA-06**: Implement `reporting/summaries.py` to export summary CSV tables (including Rural/Urban reconciliation and external Dataset A vintage comparison summary) and calculated headline findings; add unit tests for aggregation and COVID comparison.

## Milestone 4: Visualisation & Notebook

- [x] **VIZ-01**: Implement `visualization/style.py` and `visualization/charts.py` generating high-DPI PNGs under `outputs/figures/`.
- [x] **VIZ-02**: Create required Charts 1–5 (`01_india_unemployment_trend.png`, `02_three_state_trends.png`, `03_top_10_states.png`, `04_metric_correlation_heatmap.png`, `05_covid_period_comparison.png`) and Rural/Urban Chart 6 (`06_rural_urban_trend.png` from `M_Rural` & `M_Urban`) using the full 68-month cleaned dataset.
- [x] **VIZ-03**: Build `notebooks/02_unemployment_eda.ipynb` following the 17-section structure with calculated-only numbers and Markdown observation cells after every major chart.

## Milestone 5: QA, Graphify & Handover

- [x] **QAS-01**: Restart kernel and execute both notebooks (`01_dataset_audit.ipynb`, `02_unemployment_eda.ipynb`) cleanly top-to-bottom.
- [x] **QAS-02**: Run `pytest -q` and confirm all tests pass without skipped assertions.
- [x] **QAS-03**: Build/update Graphify code graph (`graphify`) on source/docs (excluding `data/raw/`) and verify dependency/architecture integrity; apply Ponytail review check.
- [x] **QAS-04**: Finalize `README.md` with actual executed findings, split sizes, limitations, and attribution; verify `git status` contains no raw data, `.venv`, or credentials.
