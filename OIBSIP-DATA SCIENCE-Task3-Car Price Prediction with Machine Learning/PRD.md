# Product Requirements Document (PRD)

## Car Price Prediction with Machine Learning

**Project type:** Beginner-friendly, end-to-end regression project  
**Primary environment:** Python + Jupyter Notebook  
**Implementation style:** One well-organised notebook, with a small supporting project structure  
**Status:** Ready for implementation

---

## 1. Project Overview

The project will build a regression model that estimates the selling price of a used car from information about the vehicle, such as its brand, age, distance driven, fuel type, and transmission. The work will cover the complete basic machine-learning workflow: obtaining the data, understanding it, cleaning it, engineering useful features, visualising patterns, training regression models, evaluating them, and interpreting the best model.

The primary deliverable is a clean, commented Jupyter Notebook that a student can run from top to bottom and understand without needing to navigate a large codebase.

### 1.1 Problem statement

Used-car prices depend on multiple factors. The goal is to learn the relationship between a car's characteristics and its selling price using historical examples, then use that relationship to predict prices for unseen cars.

### 1.2 Objective

Build and compare at least two regression models and select the best-performing model using the test-set metrics:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- R-squared (R²)

The project must also explain which input features contribute most to the selected model's predictions.

### 1.3 Intended audience

A student learning the fundamentals of data analysis, feature engineering, regression, preprocessing pipelines, model evaluation, and model interpretation.

---

## 2. Dataset

**Primary source:** [Car Price Prediction Dataset – Kaggle](https://www.kaggle.com/datasets/sukhmandeepsinghbrar/car-price-prediction-dataset)

The Kaggle page is the source of truth for the downloaded data and its licence. The exact file name, column names, units, and schema must be confirmed after downloading. Do not assume that the CSV has a particular schema merely because another project uses a similarly named dataset.

### 2.1 Download procedure

Use the simplest available option:

1. Open the Kaggle dataset link and download the dataset archive manually.
2. Extract the archive.
3. Place the relevant CSV file in `data/raw/`.
4. Set the CSV path in the notebook's configuration cell.

Kaggle CLI or KaggleHub may be used if already configured, but they are optional. Do not make the project depend on Kaggle credentials or an API token. Never put Kaggle credentials in the notebook or repository.

### 2.2 Dataset inspection requirements

Before cleaning or modelling, the notebook must display:

- File name, row count, and column count.
- Original column names.
- First five rows.
- Data types and non-null counts.
- Missing-value count and percentage by column.
- Duplicate-row count.
- Numeric and categorical column summaries.
- Unique values or value counts for important categorical columns.

The notebook must identify the target column and the available feature columns from the actual downloaded file. If the target or a required field cannot be identified, stop with a clear error message and explain which field is missing. Do not silently train on an unintended target.

### 2.3 Expected logical fields

The task expects the dataset to provide equivalents of the following fields. These are logical fields, not guaranteed literal CSV column names.

| Logical field | Purpose | Required? |
|---|---|---:|
| Car name / model name | Source for extracting the brand when a separate brand field is unavailable | Required if no brand column exists |
| Year / manufacturing year | Source for calculating car age | Yes |
| Selling price | Regression target | Yes |
| Distance driven / odometer reading | Measures how far the car has been driven | Recommended |
| Fuel type | Categorical predictor | Recommended |
| Transmission | Categorical predictor | Recommended |
| Brand | Categorical predictor; may be extracted from car name | Yes, directly or through extraction |
| Engine / power / seats / owner / seller type | Additional useful predictors, if present | Optional |

**Important distinction:** `km_driven` or a similar odometer field measures distance travelled. A field commonly named `mileage` may instead mean fuel efficiency (for example, km/l). The notebook must inspect values and units before interpreting either field. It must not treat fuel efficiency as distance driven.

### 2.4 Column-name mapping

The notebook should normalise column labels (lowercase, trim whitespace, and replace spaces or punctuation with underscores) and map recognised aliases to a small set of canonical names. Examples include:

| Canonical name | Possible source names |
|---|---|
| `car_name` | `name`, `car_name`, `model_name`, `car` |
| `year` | `year`, `model_year`, `manufacturing_year` |
| `selling_price` | `selling_price`, `sellingprice`, `price` |
| `km_driven` | `km_driven`, `kms_driven`, `kilometers_driven`, `odometer` |
| `fuel` | `fuel`, `fuel_type` |
| `transmission` | `transmission`, `transmission_type` |
| `brand` | `brand`, `make`, `manufacturer` |

Alias mapping must be conservative. In particular, if multiple possible target columns exist, inspect them and explicitly choose the correct selling-price field. Do not automatically combine or rename ambiguous columns.

---

## 3. Scope

### 3.1 In scope

- Downloading and loading the Kaggle dataset.
- Inspecting the schema and validating required fields.
- Cleaning missing values, duplicates, invalid values, and inconsistent text categories.
- Extracting brand from a car-name field when a brand field is not already available.
- Engineering `car_age` from the manufacturing year.
- Exploratory data analysis (EDA) using the required plots.
- Encoding categorical features and preparing numeric features.
- Creating a reproducible train/test split.
- Training and comparing at least two regression models.
- Evaluating models with MAE, RMSE, and R².
- Plotting feature importance for the best model.
- Saving useful plots, a model-comparison table, and the selected trained model.
- Documenting observations and limitations in the notebook.

### 3.2 Out of scope

Keep the first version focused on the notebook and the ML workflow. Do not add the following unless requested later:

- A Streamlit, Flask, FastAPI, or web application.
- A database or user authentication.
- Cloud deployment, Docker, or CI/CD.
- Deep learning or neural networks.
- XGBoost, LightGBM, CatBoost, or other extra dependencies.
- A large custom package structure or multiple notebooks for separate stages.
- Automated live car-price scraping.

---

## 4. Functional Requirements

### FR-01: Dataset loading

- Load the CSV from `data/raw/` using a configurable file path.
- Keep the raw source file unchanged.
- Display a useful error if the configured file path does not exist.
- Do not download files automatically during normal notebook execution.

### FR-02: Data cleaning

The notebook must:

1. Standardise column names and trim leading/trailing whitespace in text values.
2. Remove exact duplicate rows and report how many were removed.
3. Check missing values and report their counts and percentages.
4. Remove rows with a missing or invalid target price because those rows cannot be used for supervised training.
5. Convert numeric-looking text fields to numeric values where appropriate. For example, remove unit suffixes such as `km`, `kmpl`, `cc`, or `bhp` only when the field's meaning and format have been verified.
6. Standardise categorical text values so that values such as `Petrol`, `petrol`, and ` PETROL ` are treated consistently.
7. Check impossible values, such as negative selling prices, negative odometer readings, or implausible manufacturing years. Report and remove or correct only clearly invalid records.
8. Avoid aggressive outlier deletion. A high-priced luxury car may be valid. Investigate outliers and document any exclusion rule before applying it.

Missing feature values should normally be imputed inside the model preprocessing pipeline, not filled using statistics calculated from the complete dataset before the train/test split.

### FR-03: Feature engineering

**Car age**

- Create `car_age = reference_year - year`.
- Set `reference_year` once in a clearly labelled configuration cell. Use 2026 for this project run and explain that it should be updated deliberately when reproducing the work in a later year.
- Remove the original `year` feature from the model input after creating `car_age`, unless there is a documented reason to retain it. This avoids including two representations of essentially the same information by default.
- Detect and report future or implausible year values before calculating age.

**Brand extraction**

- If a reliable brand/make column is already present, use it.
- Otherwise, extract the brand from the car-name field using a simple, documented rule (normally the first name token, with a small set of known multi-word brand corrections only when necessary for this dataset).
- Clean the extracted brand text consistently.
- Display sample car names and their extracted brands so the result can be checked.
- Do not build a complicated NLP brand-identification system.

**Other features**

- Retain useful available fields such as distance driven, fuel type, transmission, engine capacity, maximum power, seats, owner count, and seller type when their values are sufficiently usable.
- Parse numeric values from unit-bearing text fields only when safe. If a field is inconsistent or difficult to parse reliably (for example, a mixed-format torque field), exclude it from the first model and explain why.
- Do not use identifiers or fields that reveal the target price. Avoid including a duplicate price field or a post-sale field as a predictor.

### FR-04: Exploratory Data Analysis

The notebook must include the following plots, with titles, axis labels, and short explanations:

1. **Selling-price distribution:** histogram with a KDE curve where suitable. Discuss skewness and the effect of expensive outliers.
2. **Selling price by fuel type:** box plot. Compare medians and spread across fuel categories.
3. **Selling price vs. car age:** scatter plot. Discuss the overall depreciation pattern and any visible variation.
4. **Feature correlation heatmap:** use numeric features only, including the target where useful. Explain that correlation measures linear association and does not prove causation.

Additional plots such as distance-driven vs. price or transmission vs. price may be added only if they add useful insight and do not make the notebook unnecessarily long.

Save generated figures in `outputs/figures/`.

### FR-05: Feature preparation and encoding

Use scikit-learn preprocessing objects rather than manually encoding the entire dataset before splitting.

- Numeric features: median imputation; standard scaling for the linear baseline.
- Categorical features: most-frequent imputation; `OneHotEncoder(handle_unknown="ignore")`.
- Use a `ColumnTransformer` to apply the appropriate transformation to each feature group.
- Fit all imputers, encoders, and scalers on the training data only.
- Apply the fitted transformations to the test set through a scikit-learn `Pipeline`.

This avoids test-set information leaking into preprocessing and allows the same transformations to be reused during prediction.

### FR-06: Train/test split

- Use `train_test_split` with an 80% training and 20% testing split.
- Set `random_state=42` for reproducibility.
- Do not use target stratification as though this were a classification problem.
- Separate `X` and `y` before splitting.
- Keep the test set untouched until final evaluation.

### FR-07: Model training

Train at least these two models:

1. **Linear Regression** – a simple baseline that helps establish whether a linear relationship is sufficient.
2. **Random Forest Regressor** – a tree-based model that can learn non-linear patterns and interactions.

Each model must use the same training/test split and its own complete preprocessing-plus-model pipeline. Set a reproducible `random_state` for the Random Forest.

Do not spend time on extensive hyperparameter tuning in the first version. A small, clearly explained default configuration is sufficient. More models or cross-validation can be considered as a later enhancement.

### FR-08: Model evaluation and comparison

Evaluate both models on the same held-out test set using:

- **MAE:** average absolute prediction error.
- **RMSE:** square root of the average squared prediction error; it penalises large errors more heavily than MAE.
- **R²:** proportion of target variance explained by the model relative to a mean baseline; it can be negative on poor test predictions.

Create a sorted comparison table containing the model name and all three metrics. Lower MAE and RMSE are better; a higher R² is better. Select the best model primarily by the lowest test RMSE, then use MAE and R² to discuss close results.

The notebook must not claim a model is accurate solely because it has a high R². Explain the error in the target's original unit and discuss the size and limitations of the dataset.

Save the comparison table as `outputs/model_comparison.csv`.

### FR-09: Model interpretation

- Generate a feature-importance chart for the selected best-performing model.
- Prefer **permutation importance** on the held-out test set. It works with either model and reports importance at the original input-feature level, avoiding a long list of one-hot encoded categories.
- Use a fixed random state and a reasonable number of repeats (for example, 10).
- Label the chart clearly and save it in `outputs/figures/`.
- Explain that importance indicates predictive usefulness for this fitted model; it does not prove that a feature causes a price change.

### FR-10: Prediction demonstration and model saving

- Show a small sample of actual prices, predicted prices, and absolute errors for the best model.
- Save the best complete pipeline (preprocessing plus estimator) to `models/best_car_price_model.joblib` using `joblib`.
- Demonstrate that the saved pipeline can be loaded and used for a prediction from a row with the same original input columns expected by the pipeline.
- Do not create a separate prediction application in this task.

### FR-11: Conclusion

End the notebook with a concise summary covering:

- Dataset size before and after cleaning.
- Important data-quality issues found.
- Main EDA observations.
- Model comparison and selected model.
- MAE, RMSE, and R² of the selected model.
- Most influential features.
- Limitations and possible next steps.

Do not invent results, scores, or findings before actually running the notebook.

---

## 5. Non-Functional Requirements

### NFR-01: Readability

- Use descriptive variable names.
- Keep each notebook section focused on one task.
- Add markdown explanations before major code sections.
- Add concise code comments to explain non-obvious decisions, not every line.
- Avoid deeply nested logic and unnecessary helper classes.

### NFR-02: Reproducibility

- Use a fixed random seed (`42`) for the split and stochastic model operations.
- Keep dataset and output paths relative to the project root.
- Record the configured reference year and model settings in the notebook.
- Ensure a fresh run from the first cell to the last cell works after the CSV is placed in `data/raw/`.

### NFR-03: Simplicity

- The notebook is the main implementation.
- Use scikit-learn `Pipeline` and `ColumnTransformer` for preprocessing and modelling.
- Do not create separate Python modules unless the notebook becomes genuinely difficult to maintain.
- Do not add libraries without a clear project requirement.

### NFR-04: Robustness

- Validate that the target and core fields exist before proceeding.
- Handle missing and unseen categorical values safely.
- Check for invalid numeric conversions and report how many values could not be parsed.
- Make the notebook fail with an understandable message rather than silently producing misleading output.

### NFR-05: Responsible interpretation

- Explain that the model estimates prices from historical data and does not guarantee a fair market price.
- State the geographical and time coverage of the dataset if it is documented or can be established from the data source.
- Clearly state the target's currency and unit only after verifying them from the dataset documentation or data.
- Note that data collected from listings may represent advertised prices rather than completed sale prices, if that is how the source defines the target.

---

## 6. Recommended Project Structure

Keep the repository deliberately small:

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
│       └── .gitkeep
│
├── notebooks/
│   └── car_price_prediction.ipynb
│
├── outputs/
│   ├── figures/
│   │   └── .gitkeep
│   └── model_comparison.csv       # generated when notebook runs
│
└── models/
    └── .gitkeep                  # best model generated when notebook runs
```

### Structure rules

- `data/raw/` contains the downloaded original dataset. Do not modify the raw file in place.
- `notebooks/car_price_prediction.ipynb` contains the complete cleaning, EDA, feature engineering, preprocessing, training, evaluation, interpretation, and prediction workflow.
- `outputs/figures/` contains charts generated by the notebook.
- `outputs/model_comparison.csv` contains model evaluation results.
- `models/` contains the saved best pipeline.
- Do not add `src/`, multiple notebooks, API folders, frontend folders, Docker files, or test frameworks in the first version.
- Keep the downloaded dataset, generated model, and generated outputs out of Git unless there is a specific reason to version them. The notebook and documentation should be version-controlled.

---

## 7. Dependencies

Keep `requirements.txt` limited to the required packages. Use compatible stable releases and avoid pinning old versions without a reason.

```text
pandas
numpy
scikit-learn
matplotlib
seaborn
jupyter
ipykernel
joblib
```

No GPU is required. The expected dataset size is suitable for CPU-based scikit-learn models.

---

## 8. Notebook Outline

The notebook should follow this order so the reader can understand the reasoning from raw data to final model.

| Section | Content | Expected output |
|---|---|---|
| 1. Project introduction | Problem, objective, target, workflow | Clear project context |
| 2. Imports and configuration | Imports, paths, random seed, reference year | Reproducible setup |
| 3. Load dataset | Read CSV and inspect schema | Shape, columns, sample rows |
| 4. Data quality audit | Types, nulls, duplicates, invalid values | Data-quality summary |
| 5. Data cleaning | Normalise text, convert numeric fields, handle invalid records | Clean working DataFrame |
| 6. Feature engineering | Car age and brand extraction | New feature examples |
| 7. EDA | Required distributions, box plot, scatter plot, heatmap | Saved figures and observations |
| 8. Select model features | Select available useful fields and separate target | `X` and `y` |
| 9. Train/test split | 80/20 split, random state 42 | Train and test shapes |
| 10. Preprocessing pipeline | Imputation, scaling, one-hot encoding | Reusable transformer |
| 11. Model training | Linear Regression and Random Forest | Two fitted pipelines |
| 12. Evaluation | MAE, RMSE, R², comparison table | `model_comparison.csv` |
| 13. Best-model interpretation | Permutation importance | Saved feature-importance chart |
| 14. Example predictions | Actual vs predicted prices | Small prediction table |
| 15. Save and reload model | Save/load the complete pipeline | Saved `.joblib` file and reload check |
| 16. Conclusion | Findings, limitations, future improvements | Final project summary |

---

## 9. Acceptance Criteria

The project is complete when all of the following are true:

- [ ] The dataset has been downloaded from the provided Kaggle source and stored under `data/raw/`.
- [ ] The notebook inspects the real CSV schema and validates the target and required fields.
- [ ] Missing values, duplicate rows, inconsistent categories, and invalid numeric values are handled and reported.
- [ ] `car_age` is correctly calculated from the year column using the configured reference year.
- [ ] A brand feature is used, either from an existing brand field or by extracting it from the car name.
- [ ] The notebook distinguishes odometer distance from fuel-efficiency mileage.
- [ ] All four required EDA plots are created and saved.
- [ ] Categorical features are one-hot encoded using a fitted scikit-learn preprocessing pipeline.
- [ ] The project uses an 80/20 train/test split with `random_state=42`.
- [ ] At least two regression models are trained on the same split.
- [ ] Both models are evaluated with MAE, RMSE, and R².
- [ ] The model comparison table is saved to `outputs/model_comparison.csv`.
- [ ] A feature-importance chart is produced for the best model and saved.
- [ ] Example predictions are shown with actual prices and errors.
- [ ] The complete best pipeline is saved and can be loaded again.
- [ ] The notebook runs from top to bottom without manual code edits between sections, once the dataset path is configured.
- [ ] The conclusion reports real measured results and clearly states relevant limitations.
- [ ] The repository contains no unnecessary files, services, or dependencies.

---

## 10. Implementation Plan for Antigravity

Implement the project in small, verifiable phases. Do not generate the entire project in one large step without checking the dataset first.

### Phase 1 – Inspect and scaffold

1. Read this PRD fully.
2. Create only the directory structure listed in Section 6.
3. Create `requirements.txt`, `.gitignore`, and a short `README.md`.
4. Ask the user to place the downloaded CSV in `data/raw/` if it is not present.
5. Inspect the actual CSV columns, sample rows, value formats, target units, and missing values.
6. Confirm the schema mapping before building the modelling cells. Do not invent column names.

**Checkpoint:** The raw data loads successfully and the notebook prints a trustworthy schema/data-quality summary.

### Phase 2 – Clean and explore

1. Implement the cleaning rules from FR-02.
2. Implement car-age and brand feature engineering from FR-03.
3. Check the extracted brands and numeric conversions using sample rows.
4. Create all required EDA charts and short written observations.

**Checkpoint:** The cleaned data and plots are sensible, and each engineered feature has been validated with examples.

### Phase 3 – Train and compare models

1. Select the available predictors without including the target or duplicate/leakage fields.
2. Split the data before fitting imputation, scaling, or encoding steps.
3. Build one preprocessing pipeline and use it in both model pipelines.
4. Train Linear Regression and Random Forest Regressor.
5. Evaluate both models using MAE, RMSE, and R².
6. Save and inspect the model comparison table.

**Checkpoint:** Both models run successfully, and their metrics are calculated on the same held-out test set.

### Phase 4 – Interpret and finalise

1. Select the best model based primarily on test RMSE.
2. Calculate permutation importance and create the feature-importance chart.
3. Show sample predictions and absolute errors.
4. Save and reload the complete best pipeline.
5. Complete the notebook conclusion and README instructions.
6. Restart the notebook kernel and run every cell from top to bottom to verify reproducibility.

**Final checkpoint:** All acceptance criteria in Section 9 are satisfied.

---

## 11. Antigravity Plugin Usage Guidance

Use plugins only when they reduce work or improve correctness. The project is small and notebook-centred; installing or invoking every available plugin would add unnecessary overhead.

| Plugin | Recommended use | Decision |
|---|---|---|
| **GSD** | Use one planning pass to turn this PRD into the four implementation phases above and track the checkpoints. Avoid creating a large task hierarchy. | Use if already installed and working. |
| **Context7** | Retrieve current pandas, scikit-learn, and Jupyter documentation when checking an API or resolving a version-specific issue. Ask it targeted questions rather than loading broad documentation. | Useful on demand. |
| **RTK** | Use only if Antigravity's terminal output or repeated command logs are consuming excessive context. It is not needed for the ML implementation itself. | Optional. |
| **Graphify** | A knowledge graph is unnecessary for this small project with one main notebook and a few supporting files. | Skip for this project. |
| **Ponytail** | Its exact capabilities depend on the installed plugin/version. Do not assign it a role until its plugin description and available skills have been inspected. | Do not assume it is needed. |

### Agent strategy

Use one primary Antigravity agent for implementation. A second review pass is useful only at the end: ask a reviewer to check for data leakage, incorrect target/units, invalid feature parsing, train/test contamination, and whether the notebook runs from a fresh kernel. Do not create multiple agents that independently generate the same notebook or duplicate the same analysis.

---

## 12. Instructions to the Implementing Agent

Treat this PRD as the source of truth. Follow these rules throughout implementation:

1. **Inspect before coding:** read the CSV and confirm the real schema before writing cleaning or model code.
2. **Keep it understandable:** write the notebook as an educational walkthrough. Prefer straightforward pandas and scikit-learn code over clever abstractions.
3. **Keep it small:** the notebook is the main implementation; do not create extra modules unless there is a clear need.
4. **Prevent leakage:** fit imputers, scalers, and encoders only on training data through scikit-learn pipelines. Do not use the test set to choose preprocessing rules or tune models.
5. **Preserve meaning:** do not confuse mileage/fuel economy with distance driven, and do not guess the price currency or scale.
6. **Do not fabricate:** never invent dataset columns, model results, feature importance, or conclusions.
7. **Explain decisions:** whenever a feature is parsed, retained, or dropped, briefly explain why.
8. **Validate continuously:** run the notebook after each phase and resolve errors before proceeding.
9. **Finish cleanly:** remove temporary files and unused dependencies; keep only the structure specified in Section 6 unless a genuine requirement justifies a change.

**Definition of done:** A beginner can open the notebook, understand each stage, run it with the downloaded dataset, compare the two regression models, inspect the best model's feature importance, and reproduce the final saved model without needing to understand a large software architecture.
