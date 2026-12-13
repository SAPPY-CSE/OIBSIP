# Phase 3 Analytical Layer Report — Unemployment Analysis in India

**Coverage:** `2016-01` to `2021-08` (`68` consecutive months using the full cleaned Dataset B monthly track; never restricted to the training split).
**Scope Guardrail:** Descriptive analysis only — no causal attribution and no predictive modelling.

## 1. Methodology & Provenance Distinctions

- **State-month analytical dataset (`M_Total` states, excluding `'India'`):** Retains CMIE's published state-month observations without double-aggregation and derives `estimated_labour_force` and `estimated_unemployed` cleanly.
- **National series A — Published (`M_Total['India']`):** Used as the canonical national benchmark because it includes smaller territories/Chandigarh omitted from individual state rows.
- **National series B — Reconstructed state-weighted:** Independently aggregates available states (`23–27` states/month) using labour-force weights. Median absolute discrepancy vs published `'India'` is `0.0245 pp` (max `0.4272 pp` in `2020-04`).
- **Rural vs Urban comparison:** Uses only matching two-area `(region, month)` pairs (`common_states`) for state-level weighted comparison alongside published `M_Rural['India']` and `M_Urban['India']`.

## 2. National Monthly Headline Findings (`M_Total['India']`)

- **Pre-COVID (`2016-01`–`2020-02`, 50 months):** Mean `6.59%`, pre-COVID high `9.65%` (`2016-05`).
- **COVID/lockdown & pandemic period (`2020-03`–`2021-08`, 18 months):** Mean `9.63%` (**+3.04 pp**, **+46.17%** relative), while mean LPR shifted by `-3.93 pp`.
- **Wave 1 & Wave 2 peaks:** Peaked at `23.52%` in `2020-04` (Wave 1), hit `11.84%` in `2021-05` (Wave 2), and stood at `8.32%` in `2021-08`.

## 3. State Rankings & `>= 54`-Month Coverage Sensitivity (`'India'` Excluded)

### Ranking 1 — Top 10 Across All 27 Available States

| Rank | State | Mean UR (%) | Median UR (%) | Valid Months | First–Last Month |
|---:|---|---:|---:|---:|---|
| 1 | Tripura | 22.94 | 23.44 | 47 | 2017-09..2021-08 |
| 2 | Haryana | 18.64 | 18.84 | 68 | 2016-01..2021-08 |
| 3 | Jammu & Kashmir | 15.14 | 14.58 | 67 | 2016-01..2021-08 |
| 4 | Delhi | 11.67 | 11.14 | 68 | 2016-01..2021-08 |
| 5 | Rajasthan | 11.41 | 9.91 | 68 | 2016-01..2021-08 |
| 6 | Himachal Pradesh | 11.23 | 12.87 | 68 | 2016-01..2021-08 |
| 7 | Jharkhand | 10.54 | 9.57 | 68 | 2016-01..2021-08 |
| 8 | Goa | 10.25 | 9.30 | 67 | 2016-01..2021-08 |
| 9 | Bihar | 10.15 | 10.04 | 68 | 2016-01..2021-08 |
| 10 | Kerala | 9.57 | 7.81 | 68 | 2016-01..2021-08 |

### Ranking 2 — Coverage Sensitivity Top 10 (States with >= 54 Valid Months)

| Rank | State | Mean UR (%) | Median UR (%) | Valid Months |
|---:|---|---:|---:|---:|
| 1 | Haryana | 18.64 | 18.84 | 68 |
| 2 | Jammu & Kashmir | 15.14 | 14.58 | 67 |
| 3 | Delhi | 11.67 | 11.14 | 68 |
| 4 | Rajasthan | 11.41 | 9.91 | 68 |
| 5 | Himachal Pradesh | 11.23 | 12.87 | 68 |
| 6 | Jharkhand | 10.54 | 9.57 | 68 |
| 7 | Goa | 10.25 | 9.30 | 67 |
| 8 | Bihar | 10.15 | 10.04 | 68 |
| 9 | Kerala | 9.57 | 7.81 | 68 |
| 10 | Punjab | 8.37 | 8.28 | 68 |

- **Selected three states (highest median `estimated_employed` with >= 54 months):** Uttar Pradesh, Maharashtra, West Bengal.

## 4. COVID-Period Comparison & March-Transition Sensitivity (`M_Total['India']`)

| Definition | Period | Months | Mean UR (%) | Median UR (%) | Mean LPR (%) | Mean Employed (Count) | Abs Change (pp) | Rel Change (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Primary (Pre-COVID < 2020-03-01 vs COVID >= 2020-03-01) | Pre-COVID (`2016-01`..`2020-02`) | 50 | 6.59 | 6.68 | 44.01 | 404,451,831 | — | — |
| Primary (Pre-COVID < 2020-03-01 vs COVID >= 2020-03-01) | COVID/lockdown (`2020-03`..`2021-08`) | 18 | 9.63 | 8.14 | 40.08 | 381,963,720 | +3.04 | +46.17% |
| Sensitivity (2020-03 transition excluded; >= 2020-04-01) | Pre-COVID (`2016-01`..`2020-02`) | 50 | 6.59 | 6.68 | 44.01 | 404,451,831 | — | — |
| Sensitivity (2020-03 transition excluded; >= 2020-04-01) | COVID/lockdown (`2020-04`..`2021-08`) | 17 | 9.68 | 7.97 | 39.97 | 381,147,423 | +3.09 | +46.95% |

- **Largest state-level COVID increase:** `Haryana` (**+13.45 pp**).

## 5. Rural vs Urban Summary (Matched Common State-Months & Published `'India'`)

- **Common two-area state-months (`68` months):** Weighted Rural mean = `6.87%` vs Urban mean = `8.57%`.
- **Published `'India'` Rural vs Urban (`68` months):** Rural mean = `6.85%` vs Urban mean = `8.56%`.

## 6. Correlation Analysis & Interpretation Caveats

- **Pooled Pearson (`n = 1754` state-months):** `unemployment_rate` vs `estimated_employed` = `-0.2068`, `unemployment_rate` vs `labour_participation_rate` = `+0.0412`, `estimated_employed` vs `labour_participation_rate` = `-0.0417`.
- **Within-state demeaned robustness check:** `unemployment_rate` vs `estimated_employed` = `-0.3593`, `unemployment_rate` vs `labour_participation_rate` = `+0.0801`.
- **Caveats:** `estimated_employed` is an absolute worker headcount (NOT an employment rate), so pooled correlations reflect state population scale; correlation does not establish causation.
