# Car Price Prediction with Machine Learning

A beginner-friendly, end-to-end supervised regression project that predicts used car selling prices (in **Indian Rupees, INR**) from vehicle specifications and listing attributes. The entire workflow is organised cleanly inside a single reproducible Jupyter Notebook ([notebooks/car_price_prediction.ipynb](notebooks/car_price_prediction.ipynb)).

## Objective

- Inspect and validate the real CarDekho used-car CSV (`data/raw/cardekho.csv`) without hardcoding column assumptions.
- Clean duplicates, whitespace, mixed string numerics (`max_power`), and invalid zero values while preserving the raw dataset untouched.
- Distinguish odometer distance (`km_driven`) from fuel efficiency (`mileage_km_ltr_kg`) and engineer `car_age` (using `REFERENCE_YEAR = 2026`) and `brand` (handling multi-word brands like `Land Rover` and `Ashok Leyland`).
- Perform Exploratory Data Analysis (EDA) with clearly labelled visualisations saved in `outputs/figures/`.
- Train and compare **Linear Regression** and **Random Forest Regressor** using leakage-free scikit-learn `ColumnTransformer` + `Pipeline` preprocessing on an 80/20 train/test split (`random_state=42`).
- Select the best model by lowest held-out test RMSE, inspect feature importance via **permutation importance**, verify actual-vs-predicted errors, and save/reload the complete fitted pipeline using `joblib`.

## Dataset Source & Description

- **Source:** [Kaggle – Car Price Prediction Dataset](https://www.kaggle.com/datasets/sukhmandeepsinghbrar/car-price-prediction-dataset)
- **File:** `data/raw/cardekho.csv` (`8,128` raw rows x `12` columns -> **`6,926` unique listings** after removing `1,202` exact duplicates).
- **Coverage & Target:** Historical CarDekho Indian used-car listings covering manufacturing years **1983–2020**, predicting **`selling_price` in INR** (`29,999` to `10,000,000`; cleaned median **INR 400,000**).
- **Predictors Used (`11`):**
  - *Numeric (`6`):* `car_age`, `km_driven`, `mileage_km_ltr_kg`, `engine`, `max_power`, `seats`
  - *Categorical (`5`):* `brand`, `fuel`, `seller_type`, `transmission`, `owner`

## Tech Stack

- **Language:** Python 3.x (verified on Python 3.14)
- **Data Manipulation:** `pandas`, `NumPy`
- **Machine Learning & Evaluation:** `scikit-learn` (`ColumnTransformer`, `Pipeline`, `SimpleImputer`, `StandardScaler`, `OneHotEncoder`, `LinearRegression`, `RandomForestRegressor`, `permutation_importance`)
- **Visualisation:** `matplotlib`, `seaborn`
- **Notebook & Persistence:** `Jupyter Notebook`, `ipykernel`, `joblib`

## Project Structure

```text
car-price-prediction/
│
├── PRD.md
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   └── raw/
│       ├── .gitkeep
│       └── cardekho.csv                        # original Kaggle CSV (kept unmodified)
│
├── notebooks/
│   └── car_price_prediction.ipynb              # complete Phase 1-4 ML workflow
│
├── outputs/
│   ├── figures/
│   │   ├── .gitkeep
│   │   ├── 01_selling_price_distribution.png   # target histogram + KDE
│   │   ├── 02_selling_price_by_fuel.png        # price by fuel type boxplot
│   │   ├── 03_selling_price_vs_car_age.png     # depreciation scatter + median trend
│   │   ├── 04_correlation_heatmap.png          # numeric Pearson correlations
│   │   ├── 05_selling_price_by_transmission.png# manual vs automatic prices
│   │   ├── 06_permutation_feature_importance.png # test-set permutation importance
│   │   └── 07_actual_vs_predicted.png          # held-out test actual vs predicted
│   └── model_comparison.csv                    # test MAE, RMSE, R2 comparison table
│
└── models/
    ├── .gitkeep
    └── best_car_price_model.joblib             # complete saved Random Forest pipeline
```

## Setup & Usage Instructions

### 1. Install Dependencies
*(Optional if already installed in your Python environment; recommended inside a virtual environment)*:
```bash
pip install -r requirements.txt
```

### 2. Download and Place the Dataset
1. Download the archive from [Kaggle – Car Price Prediction Dataset](https://www.kaggle.com/datasets/sukhmandeepsinghbrar/car-price-prediction-dataset).
2. Extract `cardekho.csv` into `data/raw/`.
3. The notebook resolves `data/raw/cardekho.csv` automatically via `DATA_PATH` relative to the project root.

### 3. Launch and Run the Notebook
From the project root:
```bash
jupyter notebook
```
*(If `jupyter` is not on your `PATH`, use `python -m jupyter notebook`.)*

Open `notebooks/car_price_prediction.ipynb` and choose **Kernel → Restart & Run All** to reproduce every output, figure, CSV report, and saved model from scratch. Or execute non-interactively via:
```bash
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/car_price_prediction.ipynb
```

## Machine Learning Workflow Overview

1. **Inspection & Cleaning (`Sections 3–5`):** Validate target/feature presence, remove `1,202` exact duplicates, normalize column labels and text casing, parse `max_power` (`float64`), replace physically impossible `<= 0` power/mileage values with `NaN`, and retain valid luxury/commercial outliers conservatively.
2. **Feature Engineering (`Section 6`):** Compute `car_age = 2026 - year` (dropping raw `year`) and extract `brand` (`32` brands) from `car_name`.
3. **EDA (`Section 7`):** Inspect skewed price distribution, fuel-type and transmission price differences, non-linear depreciation vs. `car_age`, and numeric Pearson correlations.
4. **Train / Test Split (`Sections 8–9`):** Split `6,926` unique rows **80/20** (`5,540` train / `1,386` test, `random_state=42`) **before** any preprocessing fit.
5. **Leakage-Free Pipelines (`Sections 10–11`):**
   - Numeric features: median imputation (`SimpleImputer(strategy="median")`), plus `StandardScaler()` for `LinearRegression` only.
   - Categorical features: most-frequent imputation + `OneHotEncoder(handle_unknown="ignore")`.
   - Trained `LinearRegression` and `RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1)` on the identical training split (`50` encoded columns).
6. **Evaluation, Interpretation & Persistence (`Sections 12–15`):** Compare on the held-out test set (`outputs/model_comparison.csv`), compute test-set `permutation_importance` (`10` repeats, `neg_root_mean_squared_error`), inspect actual-vs-predicted errors, export `models/best_car_price_model.joblib`, and confirm exact reload parity via `np.allclose()`.

## Model Evaluation Results & Selection

Measured on the held-out test set (`1,386` listings):

| Model | Test MAE (INR) | Test RMSE (INR) | Test R² | Train R² |
|---|---:|---:|---:|---:|
| **Random Forest Regressor** *(Selected)* | **72,910.28** | **128,229.04** | **0.9250** | 0.9856 |
| **Linear Regression** *(Baseline)* | 132,973.42 | 261,704.29 | 0.6877 | 0.7585 |

- **Selected Model:** **Random Forest Regressor** (lowest Test RMSE, cutting error by ~51% vs. Linear Regression because depreciation over `car_age` is non-linear and price interacts strongly with `max_power`, `engine`, and `brand`).
- **Top Features by Permutation Importance (`10` repeats, Test RMSE increase):** `max_power` (`+INR 337,356`), `car_age` (`+INR 230,126`), `engine` (`+INR 30,878`), `mileage_km_ltr_kg` (`+INR 29,743`), `km_driven` (`+INR 21,912`), and `brand` (`+INR 20,932`).
- **Saved Model:** Complete fitted preprocessing + Random Forest pipeline saved at `models/best_car_price_model.joblib`.
- **Git & Large-File Note:** `.gitignore` excludes `data/raw/cardekho.csv` and `models/*.joblib` (`~130 MB`, exceeding GitHub's `100 MB` file limit) while allowing version control of `outputs/figures/` and `outputs/model_comparison.csv`. When sharing on GitHub, either keep `models/best_car_price_model.joblib` untracked (regenerating it by running the notebook) or track `*.joblib` explicitly with **Git LFS**.

## Key Limitations

- Predictions estimate historical **1983–2020 Indian CarDekho listed prices** in INR and **do not guarantee current or fair-market transaction prices**.
- Dropping high-cardinality `car_name` removes specific trim/variant badges, while unrecorded factors (mechanical condition, accident history, city/location) are unavailable to the model.
- Across test listings, median absolute error is **INR 46,871**, whereas sparse luxury listings above INR 50L are systematically under-predicted (up to **INR 2,045,442** error on a INR 7.2M vehicle) because decision-tree ensembles cannot extrapolate beyond observed training price clusters.
- Extreme odometer entries retained conservatively (`1` km and `2.36M` km) and correlated engine/power predictors (`r = 0.68`) affect individual importance attribution and leave moderate train-to-test variance in unpruned trees (`Train R² = 0.9856` vs. `Test R² = 0.9250`).
