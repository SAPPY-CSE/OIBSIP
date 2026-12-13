# Unemployment Analysis in India (EDA)

## What This Is

A reproducible, statistically sound exploratory data analysis (EDA) project investigating unemployment patterns across Indian states and regions before and during the early COVID-19 lockdown period (March 2020 onward).

## Core Value

Deliver an academically rigorous, transparent, and fully reproducible data investigation backed by modular Python code, automated synthetic-data unit tests, labour-force-weighted aggregations, a leakage-safe chronological 80/20 holdout split, and a cleanly narrated Jupyter Notebook (`notebooks/02_unemployment_eda.ipynb`).

## Single Source of Truth

- `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md`

## Requirements

### Validated (Target Architecture & Milestones)

- **Milestone 0 — Dataset audit:** Download, inspect, profile, and compare Dataset A and Dataset B; document schemas, discrepancies, and select the canonical source without blind merging.
- **Milestone 1 — Project scaffold:** Isolated Python environment (`.venv`), `requirements.txt`, package layout under `src/unemployment_eda/`, `config.py`, `.gitignore`, `AGENTS.md`, `README.md` skeleton.
- **Milestone 2 — Data pipeline:** `loader.py`, `schema.py`, `cleaning.py`, `validation.py`, `harmonization.py`, `splitting.py` (chronological 80/20 split by unique month), plus `pytest` unit tests using synthetic DataFrames.
- **Milestone 3 — Analysis layer:** Labour-force-weighted `aggregation.py`, `regional.py`, `temporal.py`, `covid_comparison.py`, `correlation.py`, and `reporting/summaries.py`.
- **Milestone 4 — Visualisation and notebook:** `visualization/style.py`, `visualization/charts.py`, all required charts in `outputs/figures/`, and executed `notebooks/02_unemployment_eda.ipynb` with Markdown interpretations after every major chart.
- **Milestone 5 — QA and handover:** Fresh-kernel notebook execution, full `pytest -q` pass, Ponytail/statistical QA review, Graphify code graph verification, updated `README.md`, and clean `git status`.

## Constraints

- **Scope boundary:** Descriptive EDA only (no predictive model or causal claims).
- **COVID period boundary:** Pre-COVID `< 2020-03-01`; COVID/lockdown `>= 2020-03-01` (do not call early pandemic observations "Post-COVID").
- **Metric integrity:** `Estimated Employed` is a headcount, never an employment-rate percentage.
- **Aggregation integrity:** Use labour-force-weighted rates where inputs support them rather than unweighted arithmetic means of state/area rates.
- **Chronological holdout:** Split 80/20 by unique sorted calendar months (`floor(n_months * 0.8)`), keeping all rows per month together without shuffling, while preserving the full cleaned dataset for all descriptive EDA charts and tables.
- **Raw data immutability:** Never modify or commit files under `data/raw/`.

## Key Decisions

| Decision | Rationale | Outcome |
|---|---|---|
| Keep Dataset A & B strictly separated under `data/raw/` | Prevent unvalidated merging across differing CMIE snapshots and file formats | Enforced (Phase 0) |
| Enforce `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md` in `AGENTS.md` | Align session-start rules with updated specification filename | Applied |
| Initialize Git with `.gitignore` prior to downloading raw datasets | Ensure raw data, `.venv`, and credentials never appear as tracked files | Applied |
| Initial Phase 0 audit: Select Dataset A (`Unemployment in India.csv`) over merging | Rejected blind merge due to 22.37 pp May 2020 vintage gap | Superseded by Addendum (`dataset_selection_addendum.md`) |
| Phase 0 Addendum: Select Dataset B Monthly Track (`M_Total` + `M_Rural`/`M_Urban`) as standalone primary source | `68` months (`2016-01`–`2021-08`) yields `50` Pre-COVID + `18` COVID months (Wave 1 & Wave 2), `68/68` `'India'` aggregate rows, and a `54/14` month chronological holdout; Dataset A kept only as external vintage reference | Approved by user |
| Provision `.venv` with `uv` (`Python 3.12.12`) and editable `pyproject.toml` alongside `requirements.txt` | System `py -3.12` launcher was broken (`0x80070003`) and global Python is `3.14.3` (`pandas 3.0.1`); `uv` provides exact `3.12` + `pandas 2.3.3` alignment with spec | Applied (Phase 1) |

---
*Last updated: 2026-11-27 after initialization*
