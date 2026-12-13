# Phase 2 Data Pipeline & Harmonisation Report

## 1. Monthly Tracks Cleaned & National/State Separation

| Track | Source File | Banner Skipped | Raw Rows | Empty Removed | Exact Dups Removed | Final Valid Rows | National `'India'` Rows | State-Month Rows | States | Date Range (Months) | Critical Validation |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| `M_Total` | `Unemployment_Rate_M_Total.txt` | `Unemployment_Rate : Total` | 1822 | 0 | 0 | 1822 | 68 | 1754 | 27 | `2016-01` to `2021-08` (68) | PASS |
| `M_Rural` | `Unemployment_Rate_M_Rural.txt` | `Unemployment_Rate : Rural` | 1775 | 0 | 0 | 1775 | 68 | 1707 | 27 | `2016-01` to `2021-08` (68) | PASS |
| `M_Urban` | `Unemployment_Rate_M_Urban.txt` | `Unemployment_Rate : Urban` | 1882 | 0 | 0 | 1882 | 68 | 1814 | 28 | `2016-01` to `2021-08` (68) | PASS |

## 2. State Coverage Diagnostics (`M_Total` State Track, Excluding `'India'`)

- **Incomplete states (< 68 months):** `{'Goa': 67, 'Jammu & Kashmir': 67, 'Meghalaya': 44, 'Sikkim': 33, 'Tripura': 47}`
- **States below `54` valid-month sensitivity threshold:** `{'Meghalaya': 44, 'Sikkim': 33, 'Tripura': 47}`
- **Chandigarh status:** Absent from `M_Total` and `M_Rural`; present in `M_Urban` for `67` months.

## 3. Rural/Urban Harmonisation & Weighted Validation vs `M_Total`

- **Common two-area state-months (`Rural` & `Urban` both present):** `1700` pairs (`3400` long rows across `27` states).
- **Excluded unbalanced observations:** Rural-only = `{'Jammu & Kashmir': 2, 'Meghalaya': 2, 'Assam': 1, 'Goa': 1, 'Sikkim': 1}`; Urban-only = `{'Chandigarh': 67, 'Sikkim': 25, 'Assam': 8, 'Uttarakhand': 4, 'Puducherry': 3, 'Goa': 2, 'Jammu & Kashmir': 2, 'Tripura': 2, 'Kerala': 1}`.
- **State-level validation (`Weighted(M_Rural + M_Urban)` vs `M_Total` across `1700` pairs):** max UR diff = `0.009141 pp`, median = `0.002653 pp`, max employed diff = `1.0`, max LPR diff = `0.009593 pp` (`0` exceeding `0.05 pp`).
- **National `'India'` validation (`Weighted(M_Rural['India'] + M_Urban['India'])` vs `M_Total['India']` across `68` months):** max UR diff = `0.008945 pp`, max employed diff = `1.0`, max LPR diff = `0.007786 pp`.

## 4. External Dataset A Compatibility Check (Merge Blocked)

- **Compatible for merge with Dataset B `M_Rural`+`M_Urban`?** `False`
- **Grain assessment:** Both sources share state-month-area grain.
- **Discrepancy summary:** `{'matched_overlapping_rows': 740, 'max_abs_ur_diff_pp': 22.37, 'median_abs_ur_diff_pp': 0.0, 'rows_exceeding_tolerance': 52, 'rate_tolerance_pp': 0.5, 'max_abs_employed_diff': 3139893.0}`
- **Reasons:** Overlapping values diverge by up to 22.37 pp (52 rows exceed 0.50 pp tolerance).
