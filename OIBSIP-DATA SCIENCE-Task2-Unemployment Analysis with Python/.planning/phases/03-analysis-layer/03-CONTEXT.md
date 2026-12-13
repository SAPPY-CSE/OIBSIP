# Phase 3: Analytical Layer — Context

**Status:** Complete  
**Completed:** 2026-11-28  
**Scope:** Implement the reusable analytical and reporting modules under `src/unemployment_eda/analysis/` and `src/unemployment_eda/reporting/`, export analytical CSV tables and report outputs using the full 68-month (`2016-01`–`2021-08`) cleaned Dataset B track, and verify all calculations with synthetic unit tests.

## Implemented Decisions
- **Full 68-month descriptive dataset:** All Phase 3 calculations read `data/processed/m_total_*.csv`, `m_rural_india.csv`, `m_urban_india.csv`, and `m_rural_urban_common_states.csv` directly without filtering to `train.csv`.
- **Published `'India'` vs Reconstructed State-Weighted:** Published `M_Total['India']` serves as the canonical national monthly series (retaining smaller territories/Chandigarh), while `aggregate_india_monthly()` reconstructs an independent `23–27` state labour-force-weighted series for cross-check comparison (`0.0245 pp` median abs discrepancy, `0.4272 pp` max in `2020-04`).
- **State-level `'India'` exclusion & coverage sensitivity:** Every ranking (`all_states_ranking.csv` across `27` states and `sensitivity_ranking_min54m.csv` across `24` states with `>= 54` valid months), state COVID comparison, representative state selection (`Uttar Pradesh`, `Maharashtra`, `West Bengal`), and correlation analysis strictly excludes `'India'`.
- **COVID boundary & transition sensitivity:** Primary split uses `Pre-COVID` (`< 2020-03-01`, `50` months) vs `COVID/lockdown` (`>= 2020-03-01`, `18` months), supplemented by a sensitivity check dropping `2020-03` (`17` months `2020-04`–`2021-08`).
- **Rural vs Urban matched pairs:** `rural_urban_monthly_comparison()` enforces exact two-area `(region, month)` pairs (`area.nunique() == 2`, `23–27` states/month across `68` months) before weighting, alongside published `M_Rural['India']` and `M_Urban['India']`.
- **Correlation interpretation guardrails:** Keeps `estimated_employed` labelled as an absolute worker headcount, reports exact pairwise `n = 1,754` observation counts, and adds a within-state demeaned robustness matrix (`correlation_within_state_demeaned.csv`).
