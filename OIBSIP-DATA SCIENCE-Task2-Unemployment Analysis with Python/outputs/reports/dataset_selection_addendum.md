# Dataset Selection Addendum — Re-Evaluating Dataset B as Standalone Primary Source

**Date:** 2026-11-28  
**Addendum To:** [dataset_audit.md](file:///d:/CODE/Projects/OIBSIP/OIBSIP-DATA%20SCIENCE-Task2-Unemployment%20Analysis%20with%20Python/outputs/reports/dataset_audit.md)  
**Specification Reference:** `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md` (Sections 2, 3, 7, 8, and 19)

> **Purpose:** The initial Phase 0 audit rejected *merging* Dataset A and Dataset B due to CMIE snapshot vintage discrepancies (up to `22.37 pp` in May 2020) and structural incompatibilities. This addendum re-evaluates **Dataset B's three monthly files** (`Unemployment_Rate_M_Total.txt`, `Unemployment_Rate_M_Rural.txt`, `Unemployment_Rate_M_Urban.txt`) as an **independent standalone primary source** compared against **Dataset A's** `Unemployment in India.csv`—without altering any raw data or previous audit outputs.

---

## 1. Executive Decision

**Recommended Primary Source:** **Dataset B (Monthly Track)** — using `Unemployment_Rate_M_Total.txt` as the canonical national/state-level analytical dataset, paired with `Unemployment_Rate_M_Rural.txt` and `Unemployment_Rate_M_Urban.txt` for dedicated rural/urban analysis and independent labour-force-weighted cross-validation.

- **Weekly and daily files excluded:** `Unemployment_Rate_W_*.txt` (national-only weekly) and `Unemployment_Rate_-_Trailing_30_days_D_*.txt` (national-only daily `Value`) remain excluded from the primary monthly pipeline.
- **Dataset A (`Unemployment in India.csv` and `Unemployment_Rate_upto_11_2020.csv`) excluded from merging:** Kept strictly as a documented external historical-snapshot comparison; never concatenated or spliced onto Dataset B.
- **Alignment with Project Specification Section 19:** Satisfies the explicit conditional clause (*"Dataset A's rural/urban CSV was chosen as the canonical source, unless actual local audit evidence supports a better decision"*).

---

## 2. Standalone Comparison: Dataset A (`Unemployment in India.csv`) vs Dataset B (`M_Total` / `M_Rural` / `M_Urban`)

| Dimension | Dataset A (`Unemployment in India.csv`) | Dataset B (`M_Total` + `M_Rural` + `M_Urban`) | Assessment |
|---|---|---|---|
| **Time Horizon** | `2019-05-31` to `2020-06-30` (**14 unique months**) | `2016-01-31` to `2021-08-31` (**68 consecutive months**) | **Dataset B (+54 months; 4.86× longer)** |
| **Pre-COVID Baseline** (`< 2020-03-01`) | `10` months (`2019-05` to `2020-02`) | `50` months (`2016-01` to `2020-02`, >4 seasonal cycles) | **Dataset B (5× longer baseline)** |
| **COVID Period** (`>= 2020-03-01`) | `4` months (`2020-03` to `2020-06`; stops at early easing) | `18` months (`2020-03` to `2021-08`; captures Wave 1 & Wave 2) | **Dataset B (4.5× longer; captures Wave 2)** |
| **Core Metrics Present** | `unemployment_rate`, `estimated_employed`, `labour_participation_rate` | Same 3 CMIE metrics across all 3 monthly files (`0` nulls) | **Parity** |
| **National `'India'` Series** | Not present; must sum available states (`24–28` states/month) | Explicit `'India'` aggregate row in **all `68/68` months** across Total, Rural, Urban | **Dataset B (avoids omitted-UT bias)** |
| **State/UT Coverage** | `28` states/UTs (`20` with all `14` months; `Chandigarh` Urban-only `12` mos) | `M_Total`: `27` states (`22` with all `68` mos; omits `Chandigarh`). `M_Urban`: `28` states/UTs (`Chandigarh` `67/68` mos) | **Dataset A covers Chandigarh in main table; Dataset B has far deeper history** |
| **Rural / Urban Dimension** | Single file (`Area` column: `359` Rural + `381` Urban rows) | Separate `M_Rural` (`1,707` state + `68` India) and `M_Urban` (`1,814` state + `68` India) files | **Parity (Dataset B requires explicit 2-file alignment)** |
| **Data Cleaning Quirks** | `28` blank separator/trailing rows; leading spaces in headers/`Date`/`Frequency` | 1-line title banner above CSV header (`skiprows=1`), `.txt` extension, `'India'` embedded in `Region` | **Manageable in `loader.py` / `cleaning.py`** |
| **Chronological 80/20 Split** (`floor(M × 0.8)`) | `11` train (`78.6%`) / `3` test (`21.4%`); test = **only** Apr–Jun 2020 lockdown peak | `54` train (`79.4%`) / `14` test (`20.6%`); train includes baseline + Wave 1, test covers Jul 2020–Aug 2021 + Wave 2 | **Dataset B (far stronger holdout)** |
| **CMIE Survey Vintage** | Mid-2020 preliminary release (`2020-11-05` upload) | Revised Sept 2021 release (`2021-09-17` upload) | **Dataset B (later CMIE revisions)** |
| **Kaggle API Licence** | `"Other (specified in description)"` (CMIE attribution) | `"Database: Open Database, Contents: Database Contents"` (ODbL/DbCL + CMIE attribution) | **Dataset B clearer open-database licence** |

---

## 3. Focused 10-Point Suitability Analysis of Dataset B

### 3.1 Does `M_Total` independently support every mandatory EDA requirement?
**Yes — with `M_Rural` and `M_Urban` providing the rural/urban dimension.**  
`M_Total` (after excluding the `'India'` national rows from state-level tables) directly supports:
- **National monthly trend (`01_india_unemployment_trend.png`):** `68/68` consecutive monthly `'India'` observations (`2016-01` to `2021-08`).
- **Three-state time-series (`02_three_state_trends.png`):** Top 3 states by median `estimated_employed` in `M_Total` are **Uttar Pradesh** (`56,532,494`, `68/68` months), **Maharashtra** (`43,182,389`, `68/68` months), and **West Bengal** (`33,884,534`, `68/68` months)—all with 100% month coverage.
- **Top-10 states (`03_top_10_states.png`):** Computed cleanly from `27` state series in `M_Total` (led by Tripura `22.94%` [47 mos], Haryana `18.64%` [68 mos], Jammu & Kashmir `15.14%` [67 mos]), with valid-month counts explicitly displayed.
- **Correlation heatmap (`04_metric_correlation_heatmap.png`):** `1,754` state-month observations with complete `unemployment_rate`, `estimated_employed` (count), and `labour_participation_rate`.
- **Pre-COVID vs COVID comparison (`05_covid_period_comparison.png`):** `50` Pre-COVID months vs `18` COVID-period months at both national and state levels.
- **Rural vs Urban trend (`06_rural_urban_trend.png`):** Supported cleanly via `M_Rural` and `M_Urban` (`68/68` national `'India'` months + `1,700` matched two-area state-months).

### 3.2 Does 68-month coverage provide a stronger Pre-COVID and COVID comparison?
**Substantially stronger.**
- **Pre-COVID baseline (`2016-01` to `2020-02`, `50` months):** National `'India'` unemployment averaged **`6.59%`** (median `6.68%`, pre-COVID peak `9.65%` in `2016-05`), with mean labour-force participation of **`44.01%`** and mean estimated employment of **`404.45M`**. Four full pre-pandemic years establish genuine seasonal and structural baselines rather than a 10-month snapshot.
- **COVID / pandemic period (`2020-03` to `2021-08`, `18` months):** National `'India'` unemployment averaged **`9.63%`** (median `8.15%`, **+3.04 pp** or **+46.16%** relative increase vs Pre-COVID), while labour-force participation dropped to **`40.08%`** (**-3.93 pp**) and mean employment fell to **`381.96M`**.
- **Two distinct pandemic waves captured:** Wave 1 lockdown (`23.52%` in `2020-04`, `21.73%` in `2020-05`, easing to `10.18%` in `2020-06` and `6.50%` in `2020-11` / `2021-03`) AND Wave 2 (`11.84%` in `2021-05`, `9.17%` in `2021-06`, ending at `8.32%` in `2021-08`). Because Wave 2 occurs near the end of the file, March 2020 onward must still be termed the **COVID/pandemic period**, not `"Post-COVID"`.

### 3.3 Are the three required metrics available throughout all usable observations?
**Yes.** Across `M_Total` (`1,822` rows), `M_Rural` (`1,775` rows), and `M_Urban` (`1,882` rows), there are **`0` missing values**, **`0` invalid dates**, **`0` exact duplicates**, and **`0` logical-key duplicates**. Among `M_Total` state rows (`1,754` rows):
- `0` rows have `unemployment_rate < 0` or `>= 100` (`7` rows equal `0.00%`, max `75.85%`).
- `0` rows have `labour_participation_rate <= 0` or `> 100` (range `16.77%`–`72.36%`).
- `0` rows have negative `estimated_employed` (range `117,542`–`59,433,759`).

### 3.4 Is the national `'India'` observation available consistently, and what is its provenance?
**Yes — `'India'` appears in `68/68` consecutive months in `M_Total`, `M_Rural`, and `M_Urban`.**
- Comparing `M_Total['India']` against `Weighted(M_Rural['India'] + M_Urban['India'])` across all `68` months gives a maximum discrepancy of **`0.008945 pp`** in unemployment rate, **`1.0` worker** in employment count, and **`0.007786 pp`** in participation rate.
- Comparing `M_Total['India']` against the weighted sum of the `27` published state rows in `M_Total` shows a median gap of **`0.0245 pp`** (max **`0.4272 pp`** in `2020-04`) and a median employment-count gap of **`0.88%`** (max **`2.61%`**). This occurs because CMIE's national `'India'` sample includes Chandigarh and smaller territories/states not published individually (and bridges missing state-month cells such as J&K in `2020-04` and 2016–2018 NE states). Using `M_Total['India']` directly for the national monthly series is therefore **more representative** than summing partial states, provided its CMIE provenance is documented.

### 3.5 State/UT observations per month
Excluding `'India'`:
- **`M_Total` (`1,754` state-month rows across `27` states):** `23` to `27` states per month (median `26`). `2016-01`–`2017-08` generally have `24` states (`23` in `2016-04`), rising to `26` in `2018-01`–`2018-08` and `27` from `2018-09` onward (except `26` in `2018-12`, `2020-01`, `2020-02`, `2020-04`).
- **`M_Rural` (`1,707` state-month rows across `27` states):** `23` to `27` states per month (median `25`).
- **`M_Urban` (`1,814` state-month rows across `28` states/UTs):** `24` to `28` states/UTs per month (median `27`).

### 3.6 How missing state-month records affect regional rankings and trends
In `M_Total`, **`22` of `27` states have all `68/68` months**. Five states have partial coverage:
- **`Sikkim` (`33/68`):** Enters `2018-09`; missing early 2016–Aug 2018 plus `2018-12`, `2020-01`, `2020-02`.
- **`Meghalaya` (`44/68`):** Enters `2018-01`.
- **`Tripura` (`47/68`):** Enters `2017-09` (missing `2017-12`). Crucially, Tripura ranks **`#1`** in `M_Total` mean unemployment (`22.94%`), so its Pre-COVID baseline spans `29` months (`2017-09`–`2020-02`) rather than `50`.
- **`Goa` (`67/68`):** Missing only `2016-04`.
- **`Jammu & Kashmir` (`67/68`):** Missing only `2020-04` (the peak Wave 1 lockdown month, meaning its COVID-period average excludes April 2020).

**Mitigation:** Every state ranking table, chart label, and Pre-COVID/COVID comparison must display valid-month counts (`months_covered`), and national trends must use `M_Total['India']` rather than unweighted or partial state sums.

### 3.7 Are missing Chandigarh observations a meaningful limitation?
**Low impact on national findings; minor caveat for UT rankings.**
- `Chandigarh` is absent from `M_Total` and `M_Rural` (`0` rows), though present in `M_Urban` (`67/68` months, missing `2020-04`; mean Urban UR `10.27%`).
- In Dataset A (`Unemployment in India.csv`), Chandigarh was an Urban-only UT (`12` rows, mean UR `15.99%`, rank `#7/28` in mean UR) accounting for only **`0.08%`** of summed state median employment (`322,063` workers).
- Thus, omitting Chandigarh from `M_Total` state rankings does not distort all-India macro dynamics (especially since `M_Total['India']` already covers all India), but must be noted transparently as a UT coverage gap in state-level `M_Total` comparisons.

### 3.8 Can `M_Rural` and `M_Urban` support a separate rural/urban analysis?
**Yes.**
- **National Rural vs Urban (`'India'` rows):** Both `M_Rural` and `M_Urban` provide complete `68/68`-month national series (`2016-01` to `2021-08`). Rural India averaged `6.05%` Pre-COVID vs `9.09%` COVID-period (peak `22.89%`); Urban India averaged `7.74%` Pre-COVID vs `10.83%` COVID-period (peak `24.95%`).
- **State-level Rural vs Urban:** `1,700` state-months have **both** Rural and Urban observations (`114` are Urban-only—chiefly Chandigarh `67` and Sikkim `25`—and `7` are Rural-only). Requiring common state-month coverage (`n_areas == 2`) with explicit valid-month counts avoids biased rural/urban comparisons where one area is missing.

### 3.9 Does published `M_Total` agree with weighted aggregation of `M_Rural` and `M_Urban`?
**Yes — to within two-decimal rounding.**
- Across all **`1,700` two-area state-months** (`2016-01` to `2021-08`), labour-force-weighted `M_Rural + M_Urban` matches published `M_Total` with max absolute discrepancies of **`0.009141 pp`** (unemployment rate), **`1.0` worker** (estimated employed), and **`0.009593 pp`** (labour participation rate).
- On the `51` single-area state-months (`n_areas == 1` in Rural+Urban, excluding Chandigarh), `M_Total` diverges by up to **`16.81 pp`** (`47/51` differ by `> 0.01 pp`), confirming CMIE published a combined `Total` even in months where one area sub-cell was suppressed—further validating why `M_Total` should be the primary state-month source rather than reconstructing totals from incomplete area pairs.

### 3.10 Are source metadata and licence details clear for academic and GitHub use?
**Yes.** Dataset B reports Kaggle creator `Yash Patel` (`v1`, `2021-09-17T03:07:23.853Z`), Kaggle API licence **`Database: Open Database, Contents: Database Contents`** (ODbL / Database Contents License), and explicit upstream attribution `https://unemploymentinindia.cmie.com/`. Keeping raw `.txt` files excluded via `.gitignore` and citing both Kaggle and CMIE satisfies academic and open-source attribution norms.

---

## 4. Chronological 80/20 Holdout Split Comparison

Applying the specification's exact deterministic rule (`split_index = floor(n_unique_months * 0.8)` on sorted unique months, zero shuffling, keeping every row of a month together):

| Partition Metric | Dataset A (`Unemployment in India.csv`, 740 rows) | Dataset B (`M_Total` State-Month excl. `'India'`, 1,754 rows) | Dataset B (`M_Total` All Rows incl. `'India'`, 1,822 rows) |
|---|---|---|---|
| **Unique Months** | `14` (`2019-05` to `2020-06`) | `68` (`2016-01` to `2021-08`) | `68` (`2016-01` to `2021-08`) |
| **Train Months** | `11` (`78.6%`) — `2019-05` to `2020-03` | `54` (`79.4%`) — `2016-01` to `2020-06` | `54` (`79.4%`) — `2016-01` to `2020-06` |
| **Test Months** | `3` (`21.4%`) — `2020-04` to `2020-06` | `14` (`20.6%`) — `2020-07` to `2021-08` | `14` (`20.6%`) — `2020-07` to `2021-08` |
| **Train Rows** | `588` (`79.5%`) | `1,376` (`78.4%`) | `1,430` (`78.5%`) |
| **Test Rows** | `152` (`20.5%`) | `378` (`21.6%`) | `392` (`21.5%`) |
| **Holdout Structural Quality** | Poor: test contains **only** the 3 acute Wave 1 lockdown months (`2020-04`–`2020-06`) | Strong: train spans 50 Pre-COVID + 4 Wave 1 months; test spans 14 months across reopening & Wave 2 (`2021-05`) | Strong (`India` series: `54` train / `14` test months) |

**Conclusion:** Dataset B provides a meaningfully large, non-degenerate `14`-month holdout (`378` state-month rows) spanning reopening and Wave 2 while keeping the full `68`-month cleaned dataset available for all descriptive EDA charts and COVID comparisons. No predictive model is added or claimed.

---

## 5. Proposed Architecture for Dataset B & Required Adjustments

Adopting Dataset B (`M_Total` + `M_Rural` + `M_Urban`) works cleanly within the modular `src/unemployment_eda/` architecture with targeted, well-scoped updates:

1. **`loader.py`:** Add explicit `skiprows=1` support (e.g., `load_cmie_table(path, skiprows=...)`) to read Dataset B's `.txt` files cleanly while logging the skipped 1-line title banner. Exclude `_W_*.txt` and `_-_Trailing_30_days_D_*.txt`.
2. **`cleaning.py` & `validation.py`:** Separate national aggregate rows (`region == "India"`) from state-level rows (`region != "India"`) via explicit helper functions so `'India'` never contaminates state rankings, correlations, or state sums. Retain zero-rate and Wave 1 extreme values as valid observations.
3. **`harmonization.py`:** Validate schema/key alignment across `M_Total`, `M_Rural`, and `M_Urban`, identify common two-area state-months (`1,700` pairs) for rural/urban state comparisons, and retain the compatibility check blocking any merge with Dataset A (`Unemployment in India.csv`, up to `22.37 pp` May 2020 vintage gap).
4. **`splitting.py`:** Split the cleaned state-month `M_Total` table (`1,754` rows, `68` months -> `54` train / `14` test months) chronologically without shuffling, saving `data/processed/train.csv`, `data/processed/test.csv`, `outputs/tables/train_test_split_summary.csv`, and `outputs/reports/train_test_split_report.md` (reporting both state-month and national `'India'` series coverage).
5. **`aggregation.py`:** Never double-aggregate `M_Total` (already at state-month and national Total grain). Use `add_labour_force_estimates` and `aggregate_state_month` / `aggregate_india_monthly` to run independent weighted validation of `M_Rural + M_Urban` vs `M_Total` (`max diff = 0.009141 pp`) and compare `M_Total['India']` vs the 27-state weighted sum (`median diff = 0.0245 pp`, `max = 0.4272 pp`).
6. **`temporal.py`, `regional.py`, `covid_comparison.py`, `charts.py`:**
   - National trend (`01_india_unemployment_trend.png`): Uses `M_Total['India']` (`68` months) with CMIE national provenance noted.
   - Three-state trend (`02_three_state_trends.png`): **Uttar Pradesh**, **Maharashtra**, **West Bengal** (data-driven top 3 by median `estimated_employed`, all `68/68` months).
   - Top-10 states (`03_top_10_states.png`): From `M_Total` state rows (excluding `'India'`), annotating valid-month counts (`47–68`).
   - Correlation heatmap (`04_metric_correlation_heatmap.png`): From `M_Total` state rows (`1,754` state-months), labelling `estimated_employed` clearly as a count, plus optional within-state demeaned robustness check.
   - COVID comparison (`05_covid_period_comparison.png`): `50` Pre-COVID months (`2016-01`–`2020-02`) vs `18` COVID-period months (`2020-03`–`2021-08`), noting Wave 1 and Wave 2 peaks explicitly.
   - Rural vs Urban trend (`06_rural_urban_trend.png`): National Rural vs Urban from `M_Rural['India']` and `M_Urban['India']` (`68` months), backed by common-state (`n_areas == 2`) summary diagnostics.
   - Dataset A (`Unemployment in India.csv`): Documented only as an external historical-snapshot comparison in the audit/notebook notes, never merged.

---

## 6. Known Risks & Limitations to Document Throughout EDA

1. **Partial early-year coverage for 3 NE states:** Tripura (`47/68`), Meghalaya (`44/68`), and Sikkim (`33/68`) enter in 2017–2018; Goa (`67/68`) misses `2016-04` and J&K (`67/68`) misses `2020-04`. State averages and Pre-COVID/COVID changes must always report valid month counts.
2. **Chandigarh omitted from `M_Total` and `M_Rural`:** Appears only in `M_Urban` (`67/68` months); omitted from `M_Total` state rankings, though included in CMIE's national `'India'` aggregate.
3. **Banner `.txt` format:** All Dataset B files require `skiprows=1`; any reader assuming row 0 is the CSV header will fail.
4. **Still not a `"Post-COVID"` recovery series:** Ends in August 2021 right after India's severe May 2021 Wave 2 (`11.84%` national unemployment); must remain labelled as the **COVID/pandemic period**.
5. **Descriptive scope:** No causal inference or predictive modelling is implied by the 80/20 chronological split.
