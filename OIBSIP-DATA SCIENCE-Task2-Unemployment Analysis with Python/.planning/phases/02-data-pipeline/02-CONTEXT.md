# Phase 2: Data Pipeline & Chronological Split — Context & Decisions

**Phase:** 2 — Data Pipeline & Chronological Split  
**Date:** 2026-11-28  
**Specification:** `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md` (Sections 8 & 12)

## Implemented Pipeline Decisions

- **`loader.py`:** Added explicit `load_cmie_table(..., skiprows=1)` + `read_banner_line()` and `load_dataset_b_monthly()` targeting `M_Total`, `M_Rural`, and `M_Urban` exclusively (ignoring `_W_` and `_D_` files).
- **`schema.py` & `cleaning.py`:** Normalised whitespace-padded headers, stripped string columns, parsed `DD-MM-YYYY` dates with `dayfirst=True, errors="coerce"`, derived month-start `month` timestamps, coerced numerics without zero-filling, dropped empty/exact-duplicate rows while preserving `source_dataset` + `source_file` lineage, and exposed `split_national_and_state_rows()` to isolate `'India'` from state tables.
- **`validation.py`:** Built non-mutating diagnostics (`validate_schema`, `build_quality_report`) reporting nulls, invalid dates, range errors, exact vs logical-key duplicates, incomplete state coverage, and states below `MIN_SENSITIVITY_MONTHS = 54`.
- **`harmonization.py`:** Implemented `assess_source_compatibility()` (confirming Dataset A vs B merge is blocked due to `22.37 pp` May 2020 vintage gap) and `harmonize_rural_urban_pair()` (retaining `1,700` common two-area state-months, excluding unbalanced `Rural-only` / `Urban-only` / `Chandigarh` records explicitly, and reconciling `Weighted(M_Rural + M_Urban)` vs `M_Total` within `0.009141 pp` state-month and `0.008945 pp` `'India'`).
- **`splitting.py`:** Implemented `chronological_train_test_split()` and `save_split_outputs()` partitioning `68` sorted unique months into `54` train (`2016-01`..`2020-06`) and `14` test (`2020-07`..`2021-08`) with zero month overlap and zero row loss, keeping `'India'` split files (`india_train.csv` / `india_test.csv`) cleanly separated from `train.csv` / `test.csv`.
