# Unemployment Analysis in India (EDA)

> **Status:** Project Complete (Phases 0–5 verified: audit, Python 3.12 `uv` scaffold, data pipeline & `54/14` split, analytical layer/`12` CSVs, `7` high-DPI charts, executed `notebooks/02_unemployment_eda.ipynb`, `31` pytest tests, Graphify code graph, and handover QA reports).

A reproducible exploratory data analysis (EDA) project examining unemployment rate, estimated employment count, and labour-force participation rate across Indian states and regions from January 2016 to August 2021, with particular focus on the COVID-19 pandemic period beginning March 2020.

---

## 1. Objective & Core Questions

This project investigates descriptive labour-market patterns across India without making causal or predictive claims:

- How did India's national unemployment rate evolve month by month from January 2016 through August 2021?
- Which Indian states recorded the highest average unemployment rates, and how do rankings change when restricting to states with at least 54 valid months?
- How did unemployment patterns differ between Rural and Urban India?
- What happened to estimated employment counts and labour-force participation during the pandemic period?
- How are unemployment rate, estimated employment (headcount), and labour-force participation rate associated?
- Did national unemployment return toward its 2016–early-2020 pre-COVID baseline by August 2021 after Wave 1 (April–May 2020) and Wave 2 (May 2021)?

---

## 2. Dataset Sources & Selection

Both candidate Kaggle datasets (originating from CMIE: `https://unemploymentinindia.cmie.com/`) were audited separately in [outputs/reports/dataset_audit.md](outputs/reports/dataset_audit.md) and [outputs/reports/dataset_selection_addendum.md](outputs/reports/dataset_selection_addendum.md).

- **Approved Primary Track — [Dataset B (Yash Patel, Kaggle)](https://www.kaggle.com/datasets/ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india):**
  - `Unemployment_Rate_M_Total.txt`: Primary national (`India`, `68/68` months) and state-level (`27` states, `1,754` state-month rows) analytical source (`2016-01-31` to `2021-08-31`).
  - `Unemployment_Rate_M_Rural.txt` and `Unemployment_Rate_M_Urban.txt`: Separate Rural/Urban analysis tracks and independent labour-force-weighted validation against `M_Total`.
  - Weekly (`_W_*.txt`) and daily trailing-30-day (`_-_Trailing_30_days_D_*.txt`) files are excluded from the primary monthly pipeline.
- **External Historical-Vintage Reference Only — [Dataset A (Gokul Raj Kuppan, Kaggle)](https://www.kaggle.com/datasets/gokulrajkmv/unemployment-in-india):**
  - Audited in `outputs/reports/dataset_audit.md`; **never merged or spliced** into Dataset B due to CMIE export vintage discrepancies up to `22.37 pp` in May 2020.

### Important Data Caveats

- **National vs State separation:** Dataset B monthly files embed national `'India'` rows inside `Region`; `'India'` is always separated from state-level tables and excluded from state rankings and correlations.
- **Partial early state coverage & omitted UT:** `22/27` states in `M_Total` cover all `68` months, while `Tripura` (`47/68`), `Meghalaya` (`44/68`), `Sikkim` (`33/68`), `Goa` (`67/68`), and `Jammu & Kashmir` (`67/68`) have partial timelines, and `Chandigarh` appears only in `M_Urban` (`67/68`). Rankings report valid-month counts and include a `>= 54`-month sensitivity ranking.
- **Count vs rate:** `Estimated Employed` is an absolute headcount estimate, never an employment-rate percentage.
- **Pandemic-period wording:** Observations from `2020-03-01` through `2021-08-31` capture Wave 1 and Wave 2 and are referred to as the **COVID/lockdown & pandemic period**, not `"Post-COVID"`.

---

## 3. Tech Stack

- Python 3.12 (`uv` virtual environment)
- `pandas`, `numpy`, `matplotlib`, `seaborn`
- `jupyterlab`, `ipykernel`, `pytest`

---

## 4. Project Structure

```text
.
├── AGENTS.md
├── UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md
├── pyproject.toml
├── requirements.txt
├── README.md
├── data/
│   ├── raw/                 # Untouched Kaggle downloads (gitignored)
│   ├── interim/             # Intermediate artifacts (gitignored)
│   └── processed/           # Cleaned outputs & chronological train/test splits (gitignored)
├── notebooks/
│   ├── 01_dataset_audit.ipynb
│   └── 02_unemployment_eda.ipynb   # Narrated 16-section EDA notebook (Phase 4)
├── outputs/
│   ├── figures/
│   ├── tables/
│   └── reports/
├── scripts/
│   └── audit_datasets.py
├── src/
│   └── unemployment_eda/
│       ├── config.py
│       ├── data/
│       ├── analysis/
│       ├── visualization/
│       └── reporting/
├── graphify-out/            # Codebase knowledge graph & GRAPH_REPORT.md
└── tests/
```

---

## 5. Setup & Dataset Download

### Environment setup (`uv` + Python 3.12)

```powershell
uv venv --python 3.12 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
uv pip install --python .venv\Scripts\python.exe --no-deps -e .
.venv\Scripts\python.exe -m ipykernel install --user --name unemployment-analysis --display-name "Python (Unemployment Analysis)"
```
*(Optionally activate via `.\.venv\Scripts\Activate.ps1`; invoking `.venv\Scripts\python.exe` directly avoids Windows PowerShell execution-policy restrictions.)*

### Kaggle dataset download (keep credentials private)

Configure Kaggle API credentials locally outside the repository (`~/.kaggle/kaggle.json`) or download the archives directly from Kaggle:

```powershell
kaggle datasets download -d gokulrajkmv/unemployment-in-india -p data/raw/dataset_a --unzip
kaggle datasets download -d ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india -p data/raw/dataset_b --unzip
```

---

## 6. How to Run

- **Dataset audit (Phase 0):**
  ```powershell
  .venv\Scripts\python.exe scripts/audit_datasets.py
  ```
- **Data cleaning, validation, harmonisation & chronological split (Phase 2):**
  ```powershell
  .venv\Scripts\python.exe -c "from unemployment_eda.data import run_phase2_pipeline; run_phase2_pipeline()"
  ```
  Generates cleaned national/state CSVs under `data/processed/`, chronological `train.csv` / `test.csv`, `outputs/tables/train_test_split_summary.csv`, `outputs/reports/train_test_split_report.md`, and `outputs/reports/data_pipeline_report.md`.
- **Analytical layer & summary tables (Phase 3):**
  ```powershell
  .venv\Scripts\python.exe -c "from unemployment_eda.reporting import run_phase3_analysis; run_phase3_analysis()"
  ```
  Uses all `68` consecutive months (`2016-01`–`2021-08`) of cleaned Dataset B outputs to export `12` analytical CSV tables under `outputs/tables/` and `outputs/reports/analysis_report.md`.
- **Unit tests:**
  ```powershell
  .venv\Scripts\python.exe -m pytest -v
  ```
- **Main EDA notebook (`notebooks/02_unemployment_eda.ipynb`, Phase 4):**
  Launch JupyterLab with the registered `.venv` Python 3.12 kernel (`Python (Unemployment Analysis)`), or execute top-to-bottom from a fresh kernel:
  ```powershell
  .venv\Scripts\python.exe -m jupyter lab notebooks/02_unemployment_eda.ipynb
  .venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=unemployment-analysis notebooks/02_unemployment_eda.ipynb
  ```
- **Codebase knowledge graph (`graphify`, Phase 5):**
  Inspect [`graphify-out/GRAPH_REPORT.md`](graphify-out/GRAPH_REPORT.md) or query interactively via `graphify query "<question>"`.
- **Final QA & Handover reports:** See [`outputs/reports/final_qa_report.md`](outputs/reports/final_qa_report.md) and [`outputs/reports/project_handover.md`](outputs/reports/project_handover.md).

---

## 7. Generated Visualisations, Analytical Tables & Chronological 80/20 Split

- **Generated charts (`outputs/figures/`, `200 DPI` across all `68` months):**
  1. `01_india_unemployment_trend.png` — National `'India'` monthly trend (`M_Total`, `68` months) overlaid with independent `23–27` state labour-force-weighted cross-check.
  2. `02_three_state_trends.png` — Uttar Pradesh, Maharashtra, and West Bengal trajectories (top 3 by median `estimated_employed` with `>= 54` valid months).
  3. `03_top_10_states.png` — Top 10 states by mean unemployment rate with explicit valid-month counts (`>= 54`-month sensitivity documented alongside).
  4. `04_metric_correlation_heatmap.png` — Pearson correlation heatmap (`n = 1,754`, excluding `'India'`), explicitly labelling `estimated_employed` as a headcount.
  5. `05_covid_period_comparison.png` — Pre-COVID (`2016-01`–`2020-02`, `50` mos) vs COVID/lockdown & pandemic period (`2020-03`–`2021-08`, `18` mos), displaying medians `6.680% vs 8.145%`.
  6. `06_rural_urban_trend.png` — Rural vs Urban monthly trends across matched two-area state-months (`23–27` common states/month).
  7. `07_state_month_heatmap.png` — `27`-state × `68`-month heatmap preserving missing observations visually without zero-filling.
- **Analytical CSV tables (`outputs/tables/`):** `state_month_analytical.csv`, `national_monthly_trend.csv`, `regional_summary.csv`, `all_states_ranking.csv`, `sensitivity_ranking_min54m.csv`, `three_state_monthly_trends.csv`, `covid_period_comparison.csv`, `state_covid_comparison.csv`, `rural_urban_monthly_comparison.csv`, `correlation_matrix.csv`, `correlation_within_state_demeaned.csv`, `correlation_observation_counts.csv`, `dataset_schema_summary.csv`, and `train_test_split_summary.csv`.
- **Weighted aggregation assumption:** Implied labour-force (`estimated_employed / (1 - unemployment_rate / 100)`) and working-age population denominators assume published worker counts and percentage rates share CMIE's monthly survey basis (`NaN` returned safely at `100%` UR or `0%` LPR).
- **Chronological 80/20 holdout split (Implemented & Verified in Phase 2, without shuffling):**
  - Partitioned dynamically by sorted unique months (`floor(68 * 0.8)`): **54 training months (`2016-01`–`2020-06`, 79.41% months; 1,376 state-month rows / 78.45%)** and **14 testing months (`2020-07`–`2021-08`, 20.59% months; 378 state-month rows / 21.55%)**, with matching `'India'` split (`54` / `14` rows) stored separately.
  - Zero month overlap (`month_overlap_count = 0`); all descriptive EDA charts and comparisons continue to use the complete 68-month cleaned dataset, and no predictive model is claimed.

---

## 8. Key Findings

- **National trajectory (`M_Total['India']`, `68` months):** Unemployment dipped to **`3.37%`** in `2017-07`, stood at **`7.76%`** in `2020-02`, spiked to **`23.52%`** (`2020-04`) and **`21.73%`** (`2020-05`) during Wave 1, hit **`11.84%`** during Wave 2 (`2021-05`), and ended at **`8.32%`** in `2021-08` (above the `6.59%` pre-COVID average). The reconstructed `23–27` state weighted series agrees within **`0.0245 pp` median** (`0.4272 pp` max in `2020-04`).
- **Pre-COVID vs COVID/lockdown (`2020-03-01` boundary):** Mean national UR rose from **`6.59%`** (median `6.680%`, `50` mos) to **`9.63%`** (median `8.145%`, `18` mos) (**`+3.04 pp`**, **`+46.17%`** relative), LPR fell **`-3.93 pp`** (`44.01%` -> `40.08%`), and mean employed counts declined by **`22.49M`** (`-5.56%`). Sensitivity excluding `2020-03` gives `+3.09 pp` (`9.68%` vs `6.59%`).
- **State disparities & coverage sensitivity (`'India'` excluded):** Unadjusted rankings place **`Tripura` (`22.94%`, `47/68` mos)** `#1`; restricting to `>= 54` valid months (`24` states) places **`Haryana` (`18.64%`, `68/68`)**, `Jammu & Kashmir` (`15.14%`), and `Delhi` (`11.67%`) at the top (`Haryana` also saw the largest COVID-period increase, **`+13.45 pp`**). Across large-employment states, `Uttar Pradesh` (`21.54%`) and `Maharashtra` (`20.90%`) peaked in `2020-04`, whereas `West Bengal` peaked during Wave 2 recovery (`22.14%` in `2021-06`).
- **Rural vs Urban & correlations:** Across `68` months of matched common state-months, Urban UR averaged **`8.57%`** vs **`6.87%`** Rural (`+1.71 pp` average gap; `+3.85 pp` in `2021-05`). Pooled state-month Pearson correlation (`n = 1,754`) between `unemployment_rate` and `estimated_employed` (headcount) is `-0.2068` (`-0.3593` within-state demeaned), while `estimated_employed` vs `labour_participation_rate` reverses from `-0.0417` pooled to `+0.5442` within-state once cross-state population scale is removed (descriptive, non-causal).

---

## 9. Limitations & Attribution

- Short pandemic horizon ending August 2021 (Wave 2 aftermath); descriptive non-causal scope; partial early coverage in Tripura (`47/68`), Meghalaya (`44/68`), Sikkim (`33/68`), Goa (`67/68`), and Jammu & Kashmir (`67/68`); Chandigarh absent from `M_Total` and `M_Rural`.
- **Source attribution & non-redistribution:** Centre for Monitoring Indian Economy (CMIE) via Kaggle (`ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india`, ODbL/DbCL; `gokulrajkmv/unemployment-in-india` external reference under creator-specified terms). Raw archives remain gitignored under `data/raw/` and are not redistributed in this repository.
