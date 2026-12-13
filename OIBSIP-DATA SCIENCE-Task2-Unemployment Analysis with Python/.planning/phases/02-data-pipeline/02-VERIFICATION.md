# Phase 2 Verification — Data Pipeline & Chronological Split

**Phase:** 2 — Data Pipeline & Chronological Split  
**Verified:** 2026-11-28T01:23:00+05:30  
**Status:** Passed

## Checks & Commands Executed

1. **Unit test suite (`.venv\Scripts\python.exe -m pytest -v`):** `19 passed in 0.24s` across `test_cleaning.py` (6), `test_harmonization.py` (4), `test_scaffold.py` (2), `test_splitting.py` (4), and `test_validation.py` (3) with zero warnings.
2. **Data pipeline execution (`run_phase2_pipeline()`):**
   - `M_Total`: `1,822` cleaned rows → `68` national `'India'` + `1,754` state-month rows across `27` states (`2016-01` to `2021-08`).
   - `M_Rural`: `1,775` cleaned rows → `68` `'India'` + `1,707` state-month rows across `27` states.
   - `M_Urban`: `1,882` cleaned rows → `68` `'India'` + `1,814` state-month rows across `28` states/UTs (`Chandigarh` `67` months).
   - Rural/Urban harmonisation: `1,700` matched two-area state-months (`3,400` rows); `Weighted(M_Rural + M_Urban)` vs `M_Total` max diff `0.009141 pp` (state-month) and `0.008945 pp` (`'India'`).
   - External Dataset A compatibility gate: `compatible = False` (`22.37 pp` max discrepancy across `740` matched rows; merge blocked).
   - Chronological 80/20 split: `54` train (`2016-01`–`2020-06`, `79.41%` mos, `1,376` state rows `78.45%`) / `14` test (`2020-07`–`2021-08`, `20.59%` mos, `378` state rows `21.55%`), `0` month overlap; `'India'` split `54` / `14` rows saved separately.
3. **Jupyter kernel verification (`unemployment-analysis`):** Temporary notebook execution confirmed `Python 3.12.12`, `unemployment_eda 0.1.0`, `pandas 2.3.3` without touching `01_dataset_audit.ipynb` or historical `dataset_audit.*` files.

## Next Step

Proceed to Phase 3 (`Analytical Layer`) after user review.
