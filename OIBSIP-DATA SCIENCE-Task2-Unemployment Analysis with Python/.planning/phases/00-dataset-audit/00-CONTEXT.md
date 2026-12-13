# Phase 0: Dataset Audit — Context & Acceptance Decision

**Phase:** 0 — Dataset Audit  
**Date:** 2026-11-27  
**Specification:** `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md` (Sections 2 & 7)

## Scope & Rules

- Inspect every file downloaded from Kaggle Dataset A (`gokulrajkmv/unemployment-in-india`) and Dataset B (`ysthehurricane/impact-of-covid19-on-unemployment-rate-in-india`) read-only.
- Never alter raw files under `data/raw/`.
- Verify grain, units, missingness, duplicates, date coverage, region coverage, licence metadata, and overlapping period consistency before approving any merge or primary dataset selection.

## Locked Decisions

- **Canonical Primary File:** `data/raw/dataset_a/Unemployment in India.csv` (14 months May 2019–June 2020, 740 usable observations across 28 states/UTs and Rural/Urban areas).
- **No Blind Merge:** Reject concatenation with `Unemployment_Rate_upto_11_2020.csv` (grain mismatch + up to 20.08 pp May 2020 vintage gap) and reject merging Dataset B (`.txt` banners, mixed `'India'` aggregate rows, missing Chandigarh in Rural/Total, and up to 22.37 pp May 2020 vintage gap).
- **Metric Guardrail:** Dataset A's Kaggle description mislabels `Estimated Employed` as a percentage; confirmed empirically as an absolute headcount.

## Addendum Revision (2026-11-28 — Superseded Primary Source Decision)

- **Document:** `outputs/reports/dataset_selection_addendum.md`
- **Reason:** User requested standalone re-evaluation of Dataset B's 3 monthly `.txt` files (`68` months, Jan 2016–Aug 2021) vs Dataset A (`14` months, May 2019–Jun 2020), preserving the no-blind-merge rule.
- **Revised Primary Source:** Dataset B Monthly Track:
  - `data/raw/dataset_b/Unemployment_Rate_M_Total.txt` (`1,822` rows: `68` `'India'` national rows + `1,754` state-month rows across `27` states) as canonical primary analytical dataset.
  - `Unemployment_Rate_M_Rural.txt` and `Unemployment_Rate_M_Urban.txt` as separate rural/urban tracks and independent weighted validation (`1,700` two-area state-months agree within `0.009141 pp`, `'India'` `68` months agree within `0.008945 pp`).
  - Weekly (`_W_*.txt`) and daily (`_-_Trailing_30_days_D_*.txt`) files remain excluded.
  - Dataset A (`Unemployment in India.csv`) retained strictly as a documented external vintage-comparison reference (no merging/splicing).
- **Revised 80/20 Chronological Split:** `54` training months (`2016-01`–`2020-06`, `79.4%`) / `14` testing months (`2020-07`–`2021-08`, `20.6%`), yielding `1,376` train / `378` test state-month rows (`78.4% / 21.6%`).
