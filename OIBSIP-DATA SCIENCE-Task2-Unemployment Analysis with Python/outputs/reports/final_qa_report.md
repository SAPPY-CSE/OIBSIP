# Final QA Report — Unemployment Analysis in India (EDA)

**QA Verified:** 2026-11-28  
**Project Status:** Complete (Phases 0–5 verified; descriptive EDA scope preserved)  
**Environment:** Windows, `.venv` (`CPython 3.12.12` via `uv`), kernel `unemployment-analysis` (`Python (Unemployment Analysis)`)

---

## 1. Test Suite Verification
Ran `.venv\Scripts\python.exe -m pytest -v` after all code edits:
- **Outcome:** **`31 passed, 1 warning in 4.08s`** (`0` failed, `0` skipped, zero external network dependencies):
  - `tests/test_aggregation.py` (`4`)
  - `tests/test_analysis_regional_temporal_corr.py` (`3`)
  - `tests/test_cleaning.py` (`6`)
  - `tests/test_covid_comparison.py` (`3`)
  - `tests/test_harmonization.py` (`4`)
  - `tests/test_scaffold.py` (`2`)
  - `tests/test_splitting.py` (`4`)
  - `tests/test_validation.py` (`3`)
  - `tests/test_visualization.py` (`2`, including exact `6.680% vs 8.145%` Chart 5 median legend verification)
- **AST & Code Quality Audit:** Confirmed `0` unused imports across `src/`, `scripts/`, and `tests/` (removed leftover unused `numpy` import in `analysis/temporal.py` and unused `compare_covid_periods` import in `reporting/summaries.py`). Zero hard-coded local absolute paths.

---

## 2. Fresh-Kernel Notebook Verification
Executed `notebooks/02_unemployment_eda.ipynb` from a fresh kernel via:
```powershell
.venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=unemployment-analysis notebooks/02_unemployment_eda.ipynb
```
- **Outcome:** Exit code `0`, **`41` total cells** (`26` Markdown + `15` code), `execution_count=[1..15]`, **`0` cell errors**, `0` warnings inside executed cell stream outputs, and `1` embedded inline PNG per chart cell.
- **Audit notebook (`notebooks/01_dataset_audit.ipynb`):** Intentionally preserved without in-place re-execution so Phase 0 audit timestamps (`2026-11-27T18:42:37Z`) and checksums remain unchanged; verified via preserved audit artifacts (`dataset_audit.md`, `dataset_audit.json`, `dataset_schema_summary.csv`).

---

## 3. Visualisation & Figure Integrity (`outputs/figures/`, `200 DPI`)
All `7` PNG files were regenerated during the fresh-kernel run and inspected visually:

| File | Pixel Dimensions | DPI | File Size (Bytes) | Visual Check Outcome |
|---|---:|---:|---:|---|
| `01_india_unemployment_trend.png` | `2410 × 1097` | `200` | `204,582` | PASS — Published `'India'` vs `23–27` state cross-check distinct; Mar 2020 boundary & Apr/May 2020 + May 2021 peaks legible |
| `02_three_state_trends.png` | `2410 × 1097` | `200` | `291,678` | PASS — Full `68` months for UP, Maharashtra, West Bengal; no clipped ticks or overlapping legend |
| `03_top_10_states.png` | `2211 × 1172` | `200` | `175,477` | PASS — Descending bars with `(valid/68 mos)` annotated; `Tripura (47/68)` distinguished visually |
| `04_metric_correlation_heatmap.png` | `1748 × 1322` | `200` | `131,147` | PASS — Range `[-1, +1]` centered at `0`; `Estimated Employed (Headcount, NOT Rate)` clearly labelled |
| `05_covid_period_comparison.png` | `1737 × 1096` | `200` | `126,270` | PASS — Phase 4 legend rounding fixed: displays exact **`6.680% vs 8.145%`** matching `covid_period_comparison.csv` alongside `+3.04 pp (+46.17% relative)` |
| `06_rural_urban_trend.png` | `2410 × 1096` | `200` | `238,330` | PASS — Matched common state-months (`23–27` states/mo) with `Apr 2020` Rural/Urban callout |
| `07_state_month_heatmap.png` | `2637 × 1549` | `200` | `248,373` | PASS — Continuous `68`-month grid across `27` states; missing cells clearly rendered in gray (`not filled with 0`) |

---

## 4. Statistical Consistency Reconciliation (`outputs/tables/*.csv`)
Reconciled independently against exported CSVs:
- **National monthly trend (`national_monthly_trend.csv`, `68` months `2016-01`–`2021-08`):** Published `'India'` peak **`23.52%`** in **`2020-04`** (Wave 2 **`11.84%`** in `2021-05`; `2021-08` **`8.32%`**). Median absolute discrepancy vs `23–27` state weighted reconstruction = **`0.0245 pp`** (max **`0.4272 pp`** in `2020-04`).
- **COVID period comparison (`covid_period_comparison.csv`):** Pre-COVID mean **`6.59%`** (median **`6.680%`**, `50` mos) vs COVID/lockdown mean **`9.63%`** (median **`8.145%`**, `18` mos), **`+3.04 pp`** (**`+46.17%`** relative). Sensitivity excluding `2020-03` (`17` mos) = `9.68%` (`+3.09 pp`).
- **State rankings (`'India'` excluded):** All-`27`-states #1 **`Tripura`** (`22.94%`, `47/68` mos); `>= 54`-month `24`-state sensitivity #1 **`Haryana`** (`18.64%`, `68/68` mos, also largest COVID shift `+13.45 pp`).
- **Rural vs Urban (`rural_urban_monthly_comparison.csv`):** Matched common two-area state-months (`68` mos): Urban **`8.57%`** vs Rural **`6.87%`** (`+1.71 pp` average gap).
- **Correlations (`n = 1,754` state-months):** Pooled `unemployment_rate` vs `estimated_employed` = **`-0.2068`** (`-0.3593` within-state demeaned); `estimated_employed` labelled consistently as a count; non-causal framing verified.
- **Chronological 80/20 split (`train_test_split_summary.csv`):** `54` train months (`2016-01`–`2020-06`, `1,376` state rows) vs `14` test months (`2020-07`–`2021-08`, `378` state rows), `0` month overlap, while all descriptive EDA uses the complete `68`-month cleaned set.

---

## 5. Graphify Knowledge Graph Status
- Built with installed `graphify 0.9.112` (with `.graphifyignore` excluding `/data/`, `/.venv/`, `/outputs/figures/`, `/outputs/tables/`, `dataset_audit.json`, `*.png`, `*.csv`, `*.txt`, `*.json`).
- **Indexed corpus (`54` files):** `32` Python/config files (`src/unemployment_eda/`, `scripts/`, `tests/`, `pyproject.toml`) + `22` Markdown documents (`README.md`, `AGENTS.md`, `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md`, `.planning/*.md`, `outputs/reports/*.md`).
- **Graph metrics (`graphify-out/GRAPH_REPORT.md`):** **`367` nodes**, **`878` edges** (`96% EXTRACTED`, `4% INFERRED`, `0% AMBIGUOUS`), **`20` labeled communities**, **`0` import cycles**, top God Nodes `run_phase3_analysis()` (`27` edges) and `run_phase2_pipeline()` (`21` edges).

---

## 6. Repository Integrity & Known Warnings
- **Raw data immutability:** All `11/11` files under `data/raw/` match their exact Phase 0 SHA-256 checksums (`dataset_audit.json`), with `0` mismatches.
- **Git & secret hygiene:** `.gitignore` ignores `data/raw/`, `data/interim/`, `data/processed/`, `.venv/`, `.env`, `.kaggle/`, `graphify-out/.graphify_*`, and `graphify-out/cache/`. Regex scan detected `0` credentials/secrets and `0` hard-coded local absolute paths in code, docs, or notebooks.
- **Upstream warning note:** `test_visualization.py` triggers `1` `PendingDeprecationWarning` inside `seaborn/matrix.py:243` (`self.cmap.set_bad(bad)`) when `sns.heatmap(..., center=0)` executes against `matplotlib 3.11.2`. Confirmed upstream inside `seaborn 0.13.2` rather than project code; retained without global warning suppression or modifying pinned dependencies.

---

## 7. Unresolved Limitations
- Observation window ends `2021-08` (mid-pandemic post-Wave-2 horizon; not post-pandemic recovery).
- Incomplete early coverage in `Tripura` (`47/68`), `Meghalaya` (`44/68`), `Sikkim` (`33/68`), `Goa` (`67/68`), and `Jammu & Kashmir` (`67/68`); `Chandigarh` appears only in `M_Urban` (`67/68`).
- `estimated_employed` is an absolute headcount rather than an employment rate, and implied labour-force weighting assumes CMIE's published rates and worker counts share an identical monthly survey basis.
- Strictly descriptive EDA scope—no predictive model or causal identification strategy.
