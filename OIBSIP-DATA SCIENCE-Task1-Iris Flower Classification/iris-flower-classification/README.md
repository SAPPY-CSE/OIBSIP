# 🌸 Iris Flower Classification Using Machine Learning

## Project Description

A beginner-friendly machine learning project that classifies **Iris flowers** into one of three species based on four physical measurements:

| Species | Description |
|---------|-------------|
| **Setosa** | Easily separable by petal measurements |
| **Versicolor** | Moderate overlap with Virginica |
| **Virginica** | Moderate overlap with Versicolor |

The goal is to demonstrate the complete ML workflow — from data exploration to model evaluation and comparison.

## Dataset Information

| Property | Value |
|----------|-------|
| Source | `sklearn.datasets.load_iris()` (built-in Scikit-learn) |
| Total Samples | 150 |
| Features | 4 numerical measurements (cm) |
| Target Classes | 3 species |
| Missing Values | None |
| External Download | **Not required** |

**Input Features:**
1. Sepal Length (cm)
2. Sepal Width (cm)
3. Petal Length (cm)
4. Petal Width (cm)

## Technologies Used

- **Python 3.10+**
- **Jupyter Notebook**
- **Pandas** — Data manipulation
- **NumPy** — Numerical computing
- **Scikit-learn** — Machine learning
- **Matplotlib** — Visualisation
- **Seaborn** — Statistical visualisation

## Project Structure

```text
iris-flower-classification/
│
├── README.md                  ← Project documentation
├── requirements.txt           ← Python dependencies
├── .gitignore                 ← Git ignore rules
│
├── data/
│   └── README.md              ← Dataset explanation
│
├── notebooks/
│   └── 01_iris_flower_classification.ipynb   ← Main ML notebook
│
└── outputs/
    │
    ├── figures/
    │   ├── iris_pairplot.png
    │   ├── iris_boxplots.png
    │   ├── confusion_matrix_logistic_regression.png
    │   ├── confusion_matrix_knn.png
    │   └── confusion_matrix_random_forest.png
    │
    └── metrics/
        ├── model_comparison.csv
        └── best_model_summary.txt
```

## Installation Instructions

### 1. Clone or Open the Project

```bash
cd iris-flower-classification
```

### 2. Create a Virtual Environment

**Windows (PowerShell):**
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## How to Run

### 1. Launch Jupyter Notebook

```bash
jupyter notebook
```

### 2. Open the Notebook

Navigate to:

```
notebooks/01_iris_flower_classification.ipynb
```

### 3. Execute the Notebook

Run all cells **from top to bottom** (Cell → Run All, or Shift+Enter through each cell).

All visualisations and metrics will be saved automatically in the `outputs/` directory.

## Machine Learning Workflow

The notebook follows this structured workflow:

1. **Data Loading** — Load the Iris dataset from Scikit-learn.
2. **Exploratory Data Analysis (EDA)** — Inspect shape, types, missing values, statistics, and class distribution.
3. **Data Visualisation** — Generate pairplots and boxplots to understand feature relationships.
4. **Feature Selection Discussion** — Analyse which features are most useful for classification.
5. **Data Splitting** — 80/20 stratified train/test split with `random_state=42`.
6. **Model Training** — Train Logistic Regression, KNN, and Random Forest classifiers.
7. **Model Evaluation** — Compare models using accuracy, precision, recall, F1-score, and confusion matrices.
8. **Best Model Selection** — Select the best model based on actual test results.

## Results

### Model Comparison

| Model | Accuracy | Precision (Macro) | Recall (Macro) | F1-Score (Macro) |
|---|---:|---:|---:|---:|
| **Logistic Regression** | **0.9333** | **0.9333** | **0.9333** | **0.9333** |
| KNN | 0.9333 | 0.9444 | 0.9333 | 0.9327 |
| Random Forest | 0.9000 | 0.9024 | 0.9000 | 0.8997 |

### Best Model

**Logistic Regression** was selected as the best model based on test accuracy (0.9333) and macro F1-score (0.9333) as the tie-breaker.

> Full evaluation details, confusion matrices, and the model comparison CSV are available in the `outputs/` directory.

## Conclusion

This project demonstrates a complete, beginner-friendly machine learning classification workflow using the classic Iris dataset. All three models achieved high accuracy, with Logistic Regression and KNN both reaching 93.33% accuracy on the test set.

**Key findings:**
- Petal length and petal width are the most discriminative features.
- Setosa is easily separable from the other species.
- Versicolor and Virginica show some overlap but are still well-classified.

> ⚠️ **Note:** The Iris dataset is a small, well-known educational dataset. These results should not be treated as proof of performance on larger or more complex real-world datasets.

---

*Built as part of the OASIS INFOBYTE internship programme.*

