# Phase 1: Project Scaffold — Context & Decisions

**Phase:** 1 — Project Scaffold  
**Date:** 2026-11-28  
**Specification:** `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md` (Sections 5, 6, 12, 16, 18)

## Scope & Implementation Choices

- Updated `UNEMPLOYMENT_ANALYSIS_PROJECT_GUIDE_UPDATED.md` and `AGENTS.md` to reflect approved Dataset B monthly track (`M_Total` canonical, `M_Rural`/`M_Urban` separate tracks & validation, Dataset A external comparison only), `'India'` exclusion from state aggregations/rankings, coverage-aware `>= 54` valid-month sensitivity ranking, and `54/14` chronological split (`2016-01`–`2020-06` / `2020-07`–`2021-08`).
- Provisioned `.venv` using `uv venv --python 3.12 .venv` (`CPython 3.12.12`) and installed `requirements.txt` (`pandas 2.3.3`, `numpy 2.5.5`, `matplotlib 3.11.2`, `seaborn 0.13.2`, `jupyterlab 4.6.6`, `ipykernel 6.31.0`, `pytest 9.2.0`, `kaggle 1.8.4`).
- Added minimal `pyproject.toml` for editable `unemployment-eda` installation (`uv pip install --no-deps -e .`) and `pytest` discovery (`testpaths = ["tests"]`, `addopts = "-q"`), adding `*.egg-info/` to `.gitignore`.
- Created the complete `src/unemployment_eda/` package layout with implemented `config.py` / `__init__.py` and typed Phase 2–4 placeholder stubs (no analytical pipeline logic prematurely implemented).
- Registered Jupyter kernel `unemployment-analysis` (`Python (Unemployment Analysis)`).
