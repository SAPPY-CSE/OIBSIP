# Phase 4: Visualisation & EDA Notebook — Context

**Status:** Complete  
**Completed:** 2026-11-28  
**Scope:** Implement reusable Matplotlib/Seaborn theming and chart builders under `src/unemployment_eda/visualization/`, build and execute `notebooks/02_unemployment_eda.ipynb` from a fresh registered Python 3.12 kernel (`Python (Unemployment Analysis)`), export all high-DPI PNG charts under `outputs/figures/`, and verify with synthetic unit tests.

## Implemented Decisions
- **Shared theme & safe chart lifecycle (`style.py`):** Applied clean typography (Matplotlib `"bold"`/`"normal"` weights to avoid DejaVu `semibold` font warnings), muted gridlines, hidden top/right spines, `FIGURE_DPI = 200`, non-mutating input validation (`validate_chart_dataframe`), March 2020 boundary shading (`add_covid_boundary`), and figure closing support (`finalize_and_save_figure(..., close=True|False)`).
- **Seven generated charts (`charts.py` -> `outputs/figures/`):**
  - `01_india_unemployment_trend.png`: Published `M_Total['India']` (`68` months) overlaid with reconstructed `23–27` state weighted series, highlighting Apr 2020 (`23.52%`), May 2020 (`21.73%`), and May 2021 (`11.84%`).
  - `02_three_state_trends.png`: Full `68`-month trajectories for Uttar Pradesh, Maharashtra, and West Bengal (`>= 54` months + highest median `estimated_employed` rule).
  - `03_top_10_states.png`: Horizontal bar chart sorting the top 10 states descending with explicit valid-month annotations (`Tripura 47/68` colour-distinct from `>= 54`-month states).
  - `04_metric_correlation_heatmap.png`: Diverging Pearson correlation heatmap (`vmin=-1`, `vmax=+1`, centered at `0`, `n = 1,754` state-months excluding `'India'`), explicitly labelling `Estimated Employed (Headcount, NOT Rate)`.
  - `05_covid_period_comparison.png`: Pre-COVID (`2016-01`–`2020-02`, `50` mos) vs COVID/lockdown (`2020-03`–`2021-08`, `18` mos) mean UR (`6.59%` vs `9.63%`, `+3.04 pp` / `+46.17%` relative), period medians, and March-transition sensitivity note (`+3.09 pp`).
  - `06_rural_urban_trend.png`: Matched common two-area state-month weighted Rural vs Urban trends (`23–27` states/month across `68` months).
  - `07_state_month_heatmap.png`: Optional `27` states × `68` months heatmap rendered with `pcolormesh` + explicit gray background (`missing_cell`) preserving missing coverage visibly without zero-filling.
- **Executable 16-section EDA notebook (`notebooks/02_unemployment_eda.ipynb`):** Follows every required narrative and analytical section (`41` cells: `26` Markdown + `15` code), reuses `data/`, `analysis/`, `reporting/`, and Phase 3 `outputs/tables/*.csv` without duplicating cleaning/statistical logic, confirms `train.csv`/`test.csv` (`54/14` chronological split, zero overlap) while running all descriptive EDA across all `68` months, and pairs every chart with a question/metric lead-in and data-grounded observation cell.
