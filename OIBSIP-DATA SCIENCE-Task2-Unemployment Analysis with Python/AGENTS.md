# Project Rules — Unemployment Analysis in India

## Source of truth
- Read `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md` before making project-level changes.
- Use GSD-managed roadmap and state files in `.planning/` when GSD is enabled.
- On session resumption, inspect `git status`, `.planning/STATE.md`, `.planning/ROADMAP.md`, `outputs/reports/dataset_audit.md`, and `outputs/reports/dataset_selection_addendum.md` before coding.

## Architecture
- Keep reusable code in `src/unemployment_eda/`.
- Keep notebooks focused on orchestration, outputs, and Markdown explanations.
- Do not duplicate data-cleaning or statistical logic in notebooks.
- Do not use hard-coded machine-specific absolute paths.

## Data integrity
- Never modify files under `data/raw/`.
- Use Dataset B's monthly track (`M_Total` canonical; `M_Rural` and `M_Urban` for rural/urban analysis and validation) and exclude weekly/daily `.txt` files from the primary monthly pipeline.
- Keep Dataset A (`Unemployment in India.csv`) strictly as an external historical-vintage comparison; never merge or splice it into Dataset B.
- Separate national `'India'` rows (`region == "India"`) from state rows cleanly; exclude `'India'` from every state-level aggregation, ranking, and correlation.
- Never combine datasets until schema, units, observational grain, date coverage, and overlapping values have been checked.
- Never fill missing rates with zero or a convenient mean.
- Preserve source-file lineage (`source_dataset`, `source_file`) in prepared data.
- Keep `estimated_employed` labelled as a count, not an employment rate.

## Statistical integrity
- Base the national monthly trend on the published `M_Total` `'India'` series (`68` months, `2016-01`–`2021-08`) with CMIE provenance documented, and use labour-force-weighted aggregation for `M_Rural + M_Urban` validation and state-sum checks.
- Report valid-month counts for every state ranking and include a sensitivity ranking restricted to states with at least `54` valid months.
- State the COVID boundary: Pre-COVID is before `2020-03-01`; COVID/lockdown & pandemic period starts `2020-03-01` (do not label March 2020–August 2021 as "Post-COVID").
- Use percentage points (pp) for absolute rate differences.
- Create the 80/20 partition chronologically by unique month (`54` train `2016-01`–`2020-06` / `14` test `2020-07`–`2021-08` on state-month `M_Total`), without shuffling; keep all rows from a month together.
- Never use test-period observations for model fitting, feature selection, preprocessing fit, or hyperparameter tuning in any future predictive extension.
- Keep all `68` months of cleaned observations for the descriptive EDA; the holdout split must not remove data from required charts or comparisons.
- Do not claim correlation proves causation or that a descriptive comparison proves a causal COVID effect.
- Never invent numeric findings; calculate them from the current data.

## Code quality
- Use type hints, docstrings, clear names, and small functions.
- Add/update pytest tests for data and calculation changes.
- Do not suppress all warnings globally.
- Save required charts and tables under `outputs/`.
- Execute the complete notebook from a fresh kernel before completion.

## Completion report
- List changed files, commands/tests executed, test results, charts generated, and known limitations.
- Do not report completion while tests or notebook execution are failing.
