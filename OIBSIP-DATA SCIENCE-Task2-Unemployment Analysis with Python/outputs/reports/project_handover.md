# Project Handover Guide — Unemployment Analysis in India (EDA)

**Project:** Exploratory Data Analysis of Unemployment in India (`2016-01` to `2021-08`)  
**Single Source of Truth:** `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md`  
**Status:** Complete and ready for handover (Phases 0–5 verified)

---

## 1. Project Overview
This project delivers a modular, reproducible descriptive analysis of India's monthly unemployment rate, estimated employment count, and labour-force participation rate across **January 2016 – August 2021 (`68` consecutive months)**, examining national trends, state rankings with coverage sensitivity (`>= 54` valid months), Rural vs Urban differences, variable correlations, and comparisons across the `2020-03-01` COVID/lockdown boundary.

---

## 2. Folder Structure
```text
.
├── AGENTS.md                                      # Project rules & statistical guardrails
├── UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md # Authoritative project specification
├── README.md                                      # GitHub entry-point documentation
├── pyproject.toml & requirements.txt              # Python 3.12 package & dependency spec
├── data/
│   ├── raw/                                       # Read-only Kaggle archives (gitignored; never edit)
│   ├── interim/                                   # Intermediate cleaned tables (gitignored)
│   └── processed/                                 # Canonical CSVs & 54/14 chronological splits (gitignored)
├── scripts/
│   └── audit_datasets.py                          # Phase 0 non-destructive raw file audit
├── src/unemployment_eda/
│   ├── config.py                                  # Relative paths & analytical constants
│   ├── data/                                      # loader, schema, cleaning, validation, harmonization, splitting
│   ├── analysis/                                  # aggregation, regional, temporal, covid_comparison, correlation
│   ├── visualization/                             # style theme & 7 Matplotlib/Seaborn plotters
│   └── reporting/                                 # CSV table exports & headline report generation
├── notebooks/
│   ├── 01_dataset_audit.ipynb                     # Phase 0 audit notebook
│   └── 02_unemployment_eda.ipynb                  # Primary 16-section EDA deliverable (executed)
├── tests/                                         # 31 deterministic synthetic-data pytest tests
├── outputs/
│   ├── figures/                                   # 7 high-DPI PNG charts (200 DPI)
│   ├── tables/                                    # Schema summary, split summary, and 12 analytical CSVs
│   └── reports/                                   # Audit, pipeline, split, analysis, QA, and handover reports
└── graphify-out/                                  # Knowledge graph (`graph.json`, `GRAPH_REPORT.md`, `graph.html`)
```

---

## 3. Environment & Dataset Setup (Fresh Windows / PowerShell Checkout)
1. **Create Python 3.12 virtual environment and install dependencies (`uv`):**
   ```powershell
   uv venv --python 3.12 .venv
   uv pip install --python .venv\Scripts\python.exe -r requirements.txt
   uv pip install --python .venv\Scripts\python.exe --no-deps -e .
   .venv\Scripts\python.exe -m ipykernel install --user --name unemployment-analysis --display-name "Python (Unemployment Analysis)"
   ```
   *(If PowerShell allows script activation, `.\.venv\Scripts\Activate.ps1` is optional; invoking `.venv\Scripts\python.exe` directly avoids Windows execution-policy blocks.)*
2. **Download Kaggle datasets locally without committing credentials (`~/.kaggle/kaggle.json`):**
   ```powershell
   kaggle datasets download -d gokulrajkmv/unemployment-in-india -p data/raw/dataset_a --unzip
   kaggle datasets download -d ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india -p data/raw/dataset_b --unzip
   ```
   **Data usage note:** Raw CMIE archives under `data/raw/` remain the user's local download and are excluded by `.gitignore` rather than redistributed in Git.

---

## 4. How to Reproduce Every Deliverable
- **Run unit & integration test suite (`31` tests, no internet needed):**
  ```powershell
  .venv\Scripts\python.exe -m pytest -v
  ```
- **Run Phase 2 cleaning, harmonisation & `54/14` chronological split:**
  ```powershell
  .venv\Scripts\python.exe -c "from unemployment_eda.data import run_phase2_pipeline; run_phase2_pipeline()"
  ```
- **Run Phase 3 analytical exports (`12` CSVs + `analysis_report.md`):**
  ```powershell
  .venv\Scripts\python.exe -c "from unemployment_eda.reporting import run_phase3_analysis; run_phase3_analysis()"
  ```
- **Launch or re-execute the main EDA notebook (`Python (Unemployment Analysis)` kernel):**
  ```powershell
  .venv\Scripts\python.exe -m jupyter lab notebooks/02_unemployment_eda.ipynb
  .venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=unemployment-analysis notebooks/02_unemployment_eda.ipynb
  ```
- **Optional Phase 0 raw audit script (overwrites audit timestamp on re-run):**
  ```powershell
  .venv\Scripts\python.exe scripts/audit_datasets.py
  ```
- **Query the codebase knowledge graph (`graphify`):**
  ```powershell
  graphify query "run_phase3_analysis" --budget 600
  ```

---

## 5. Generated Charts, Tables & Reports
- **Charts (`outputs/figures/`, `200 DPI`):** `01_india_unemployment_trend.png`, `02_three_state_trends.png`, `03_top_10_states.png`, `04_metric_correlation_heatmap.png`, `05_covid_period_comparison.png`, `06_rural_urban_trend.png`, and optional `07_state_month_heatmap.png`.
- **Analytical CSV tables (`outputs/tables/`):** `state_month_analytical.csv`, `national_monthly_trend.csv`, `regional_summary.csv`, `all_states_ranking.csv`, `sensitivity_ranking_min54m.csv`, `three_state_monthly_trends.csv`, `covid_period_comparison.csv`, `state_covid_comparison.csv`, `rural_urban_monthly_comparison.csv`, `correlation_matrix.csv`, `correlation_within_state_demeaned.csv`, `correlation_observation_counts.csv`, plus `dataset_schema_summary.csv` and `train_test_split_summary.csv`.
- **Markdown reports (`outputs/reports/`):** `dataset_audit.md`, `dataset_selection_addendum.md`, `data_pipeline_report.md`, `train_test_split_report.md`, `analysis_report.md`, `final_qa_report.md`, and `project_handover.md`.

---

## 6. Key Statistical Assumptions & Guardrails
- **Canonical data track:** Dataset B monthly files (`Unemployment_Rate_M_Total.txt` canonical; `M_Rural.txt` & `M_Urban.txt` for Rural/Urban comparison and `< 0.01 pp` reconciliation). Weekly/daily `.txt` files and Dataset A (`22.37 pp` May 2020 snapshot discrepancy) are never merged into Dataset B.
- **National vs state isolation:** `'India'` rows are stored separately and excluded from every state aggregation, ranking, representative selection, and correlation matrix.
- **Weighted aggregation:** Combining areas or states weights rates by derived `estimated_labour_force` and `implied_working_age_population` rather than arithmetic averages (assuming `estimated_employed` and published rates share CMIE's monthly survey basis, returning `NaN` rather than `0`/`inf` at `100%` UR or `0%` LPR).
- **COVID period boundary:** Pre-COVID `< 2020-03-01` (`50` mos) vs COVID/lockdown & pandemic `>= 2020-03-01` (`18` mos), with absolute changes expressed in `pp` separately from `%` relative changes and never termed `"Post-COVID"`.
- **Headcount caveat & holdout hygiene:** `estimated_employed` is an estimated worker headcount; `train.csv` (`54` mos `2016-01`–`2020-06`) / `test.csv` (`14` mos `2020-07`–`2021-08`) split without shuffling while all descriptive EDA uses the complete `68`-month data.

---

## 7. Known Limitations & Recommended Future Extensions
- **Limitations:** `Tripura` (`47/68`), `Meghalaya` (`44/68`), `Sikkim` (`33/68`), `Goa` (`67/68`), and `Jammu & Kashmir` (`67/68`) have partial early timelines; `Chandigarh` exists only in `M_Urban` (`67/68`); the series ends mid-pandemic (`2021-08`); no causal claims can be supported from observational time-series shifts alone.
- **Next steps for future work:**
  1. Extend coverage with newer CMIE releases after `2021-08` (subject to the Phase 2 `assess_source_compatibility` vintage gate before any concatenation).
  2. Fit and cross-validate forecasting models strictly within `data/processed/train.csv` (`2016-01`–`2020-06`) and perform a single final holdout evaluation on `data/processed/test.csv` (`2020-07`–`2021-08`).
  3. Incorporate compatible state-level working-age population denominators if a genuine employment-to-population rate (`%`) is required.
