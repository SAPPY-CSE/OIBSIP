# PRD — Iris Flower Classification Using Machine Learning

## 1. Project Overview

**Project Name:** Iris Flower Classification  
**Project Type:** Machine Learning — Supervised Classification  
**Difficulty Level:** Beginner  
**Primary Language:** Python  
**Development Environment:** Jupyter Notebook  
**Libraries:** Scikit-learn, Pandas, NumPy, Matplotlib, Seaborn

### Project Objective

Build a simple, efficient, and well-documented machine learning classification project that predicts the species of an Iris flower based on four physical measurements:

1. Sepal Length (cm)
2. Sepal Width (cm)
3. Petal Length (cm)
4. Petal Width (cm)

The model must classify each flower into one of three species:

- Setosa
- Versicolor
- Virginica

Use the Iris dataset provided directly by `sklearn.datasets.load_iris()`. No external dataset download or API is required.

### Expected Outcome

At the end of the project, we should have:

- A completely functional Jupyter Notebook.
- Exploratory Data Analysis (EDA).
- Clear and meaningful data visualisations.
- A comparison of at least three machine learning classification algorithms.
- Evaluation of each model using accuracy, precision, recall, F1-score, and confusion matrices.
- Identification of the best-performing model based on actual evaluation results.
- A README explaining the project and how to run it.
- Saved visualisations and evaluation results.

---

## 2. Important Development Instructions

Follow these instructions throughout development:

1. Keep the project beginner-friendly. Avoid unnecessarily complicated code, advanced architectures, or excessive abstraction.
2. Write clean, readable, properly commented Python code.
3. Use descriptive variable names.
4. Add Markdown explanations before important code sections in the notebook.
5. Keep the primary implementation inside a single Jupyter Notebook.
6. Do not unnecessarily divide a small project into multiple Python scripts.
7. Do not download the Iris dataset from external websites.
8. Do not introduce deep learning, neural networks, TensorFlow, PyTorch, Flask, or web development.
9. Do not add unnecessary dependencies.
10. Do not hardcode model performance or claim an accuracy that has not been obtained by executing the code.
11. Use reproducible results with `random_state=42`.
12. Every notebook cell must execute successfully in the correct order.

**Important:** Build the entire working project, rather than just providing instructions or isolated code snippets.

---

## 3. Project Folder Structure

Create the following folder structure.

```text
iris-flower-classification/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   └── README.md
│
├── notebooks/
│   └── 01_iris_flower_classification.ipynb
│
└── outputs/
    │
    ├── figures/
    │   ├── iris_pairplot.png
    │   ├── iris_boxplots.png
    │   └── confusion_matrix_*.png
    │
    └── metrics/
        ├── model_comparison.csv
        └── best_model_summary.txt
```

### Folder Responsibilities

**Root folder**

Contains the main project documentation, dependency list, and Git configuration.

**data/**

Contains a README explaining that the dataset is loaded directly from Scikit-learn. Do not create or download unnecessary CSV files.

**notebooks/**

Contains the main Jupyter Notebook. All data loading, EDA, visualisation, model training, and evaluation must be implemented here.

**outputs/figures/**

Stores all generated visualisations, including the pairplot, boxplots, and confusion matrices.

**outputs/metrics/**

Stores the model comparison CSV and a short summary of the best-performing model.

Create these output directories automatically if they do not exist.

Do not create empty Python modules or unnecessary folders.

---

# 4. Development Plan — Follow These Phases in Order

## PHASE 1 — Environment Setup and Project Initialisation

### Step 1.1: Inspect the Environment

Before creating anything:

- Check the available Python installation.
- Check whether Jupyter Notebook is installed.
- Check whether the required libraries are already installed.
- Check the currently selected workspace and avoid overwriting unrelated files.

Use Python 3.10 or later where possible.

### Step 1.2: Create the Project Structure

Create the complete folder structure described in Section 3.

### Step 1.3: Create requirements.txt

Include only the libraries required for this project.

Expected dependencies:

```text
jupyter
ipykernel
numpy
pandas
scikit-learn
matplotlib
seaborn
```

Avoid unnecessary libraries.

### Step 1.4: Set Up a Virtual Environment

If a suitable project environment does not already exist, create a virtual environment named `.venv`.

For Windows PowerShell:

```powershell
py -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

pip install -r requirements.txt
```

For Linux/macOS:

```bash
python3 -m venv .venv

source .venv/bin/activate

python -m pip install --upgrade pip

pip install -r requirements.txt
```

Ensure the notebook uses the correct Python environment and kernel.

### Phase 1 Completion Criteria

- [ ] Project folders created.
- [ ] requirements.txt created.
- [ ] Dependencies installed successfully.
- [ ] Jupyter Notebook launches successfully.
- [ ] Correct Python kernel is selected.

---

## PHASE 2 — Build the Jupyter Notebook and Load the Dataset

File:

`notebooks/01_iris_flower_classification.ipynb`

Create the notebook with a professional, readable structure.

### Step 2.1: Notebook Introduction

Start the notebook with a Markdown cell containing:

- Project title.
- Project objective.
- Short description of the Iris classification problem.
- Dataset information.
- Input features.
- Target classes.
- Libraries being used.

### Step 2.2: Import Required Libraries

Import the necessary libraries.

Expected imports:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    ConfusionMatrixDisplay
)
```

Use a consistent Seaborn visualisation theme.

Set a sensible figure size and ensure plots are readable.

### Step 2.3: Configure Project Paths

Configure the project root and output directories.

The notebook must work when launched either from the project root or from the notebooks folder.

Use `pathlib.Path` rather than hardcoding machine-specific paths.

Automatically create:

- `outputs/figures/`
- `outputs/metrics/`

### Step 2.4: Load the Iris Dataset

Load the dataset using:

```python
iris = load_iris(as_frame=True)
```

Convert the dataset into a Pandas DataFrame.

Extract:

- Feature columns.
- Target column.
- Target class names.

Create a human-readable `species` column by mapping the numeric target values to their corresponding species names.

The final DataFrame should contain:

```text
sepal length (cm)
sepal width (cm)
petal length (cm)
petal width (cm)
target
species
```

### Step 2.5: Understand the Dataset

Display:

1. First five rows using `head()`.
2. Last five rows using `tail()`.
3. Dataset shape.
4. Feature names.
5. Target names.
6. Number of samples.
7. Number of features.
8. Number of unique species.
9. Distribution of each species.

Add a short Markdown explanation of what the dataset contains.

### Phase 2 Completion Criteria

- [ ] Dataset loads directly from Scikit-learn.
- [ ] No external download is involved.
- [ ] DataFrame is created correctly.
- [ ] Species names are mapped correctly.
- [ ] Dataset dimensions and class distribution are displayed.

---

## PHASE 3 — Exploratory Data Analysis (EDA)

This section is important because we need to understand the dataset before training any machine learning model.

Create a Markdown heading:

`## 3. Exploratory Data Analysis (EDA)`

### Step 3.1: Dataset Shape

Display the number of rows and columns.

Explain what each represents.

Expected dataset dimensions before adding the readable species column are 150 rows and 5 columns.

### Step 3.2: Data Types

Use:

```python
df.info()
```

Display the data types of all columns.

Explain which columns contain numerical measurements and which columns represent the target/species information.

### Step 3.3: Missing Value Analysis

Use:

```python
df.isnull().sum()
```

Display the number of missing values in every column.

Also calculate the total number of missing values.

If missing values exist, investigate and handle them appropriately.

Do not unnecessarily modify this dataset.

### Step 3.4: Descriptive Statistics

Use:

```python
df.describe()
```

Display:

- Count
- Mean
- Standard deviation
- Minimum
- 25th percentile
- Median
- 75th percentile
- Maximum

Explain briefly what these statistical measurements tell us about the dataset.

### Step 3.5: Species Distribution

Display the number of samples belonging to each species.

Create a count plot showing:

- Setosa
- Versicolor
- Virginica

Explain whether the dataset is balanced.

### Step 3.6: Duplicate Check

Check the number of duplicated records.

Do not automatically delete duplicate-looking measurements. Investigate them and explain your decision.

### Phase 3 Completion Criteria

- [ ] Shape checked.
- [ ] Data types displayed.
- [ ] Null values checked.
- [ ] Descriptive statistics displayed.
- [ ] Species distribution visualised.
- [ ] Duplicate records checked.
- [ ] Findings explained in Markdown.

---

## PHASE 4 — Data Visualisation

Create a Markdown heading:

`## 4. Data Visualisation`

Use Matplotlib and Seaborn.

All plots must have meaningful titles, axis labels, and readable legends.

Save the generated plots inside:

`outputs/figures/`

### Step 4.1: Pairplot

Create a Seaborn pairplot.

Requirements:

- Use all four numerical features.
- Colour the observations according to species.
- Display the feature distributions.
- Show relationships between pairs of features.
- Include a readable species legend.

Use a structure similar to:

```python
sns.pairplot(
    df,
    vars=feature_columns,
    hue="species",
    corner=True,
    diag_kind="hist"
)
```

Save the plot as:

`iris_pairplot.png`

Add a Markdown explanation of the important observations.

Pay particular attention to how petal measurements help separate the three species.

### Step 4.2: Boxplots

Create boxplots for all four numerical features.

Requirements:

- Sepal Length
- Sepal Width
- Petal Length
- Petal Width

Prefer a 2 × 2 subplot arrangement.

Each boxplot should show the distribution of the respective feature across the three species.

Save the figure as:

`iris_boxplots.png`

Explain:

- How the median differs between species.
- Whether the distributions overlap.
- Whether any potential outliers are visible.
- Which measurements appear most useful for classification.

### Step 4.3: Visualisation Observations

Add a Markdown section summarising the findings.

Use the following as points to investigate, rather than blindly hardcoding the conclusion:

- Petal length and petal width are generally highly useful for distinguishing species.
- Setosa is relatively easy to separate using petal measurements.
- Versicolor and Virginica show some overlap.
- Sepal measurements may be less discriminative when considered individually.

Base the final discussion on the plots generated from the actual dataset.

### Phase 4 Completion Criteria

- [ ] Pairplot generated.
- [ ] Four feature boxplots generated.
- [ ] All plots have proper titles and labels.
- [ ] Images saved in the correct folder.
- [ ] Visual observations documented.

---

## PHASE 5 — Feature Selection Discussion and Data Preparation

Create a Markdown heading:

`## 5. Feature Selection and Data Preparation`

### Step 5.1: Define Features and Target

Separate the independent and dependent variables.

**Independent variables (X):**

- Sepal Length
- Sepal Width
- Petal Length
- Petal Width

**Dependent variable (y):**

- Iris species target.

Use the original numeric target for machine learning.

Keep all four features in the initial training process.

### Step 5.2: Feature Selection Discussion

Discuss which features are most discriminative based on the pairplot and boxplots.

Explain:

1. Why petal length is useful.
2. Why petal width is useful.
3. Why sepal features may be less discriminative.
4. Why all four features will initially be retained.

Do not introduce complex feature-selection algorithms.

The purpose is to demonstrate that we understand the relationship between the input measurements and the target classes.

### Step 5.3: Train/Test Split

Split the dataset into training and testing sets.

Use:

```python
train_test_split()
```

Requirements:

- Training data: 80%.
- Testing data: 20%.
- `random_state=42`.
- `stratify=y`.

The stratified split is important because it maintains the class distribution in both sets.

Display:

- X_train shape.
- X_test shape.
- y_train shape.
- y_test shape.

Explain why the dataset is split before model training.

### Step 5.4: Feature Scaling

Some machine learning algorithms are sensitive to feature scales.

Use `StandardScaler` for:

- Logistic Regression.
- K-Nearest Neighbours.

Implement scaling inside Scikit-learn Pipelines.

This ensures that the scaler is fitted using training data only and that information from the test data does not leak into training.

Random Forest does not require feature scaling, so use it without a scaler.

### Phase 5 Completion Criteria

- [ ] Features and target separated.
- [ ] Feature selection reasoning documented.
- [ ] 80/20 train/test split performed.
- [ ] Stratification applied.
- [ ] Random state fixed.
- [ ] Scaling correctly implemented without data leakage.

---

## PHASE 6 — Train Machine Learning Classification Models

Create a Markdown heading:

`## 6. Model Training`

Train and compare three different classification algorithms.

Use the following models:

### Model 1: Logistic Regression

Purpose:

A supervised classification algorithm that estimates the probability of an input belonging to a particular class.

Requirements:

- Use `LogisticRegression`.
- Set `max_iter=1000`.
- Apply `StandardScaler` using a Pipeline.
- Fit the model using training data.
- Generate predictions using testing data.

### Model 2: K-Nearest Neighbours (KNN)

Purpose:

A classification algorithm that predicts a class based on the nearest data points.

Requirements:

- Use `KNeighborsClassifier`.
- Set `n_neighbors=5`.
- Apply `StandardScaler` using a Pipeline.
- Fit using training data.
- Generate predictions using testing data.

### Model 3: Random Forest Classifier

Purpose:

An ensemble classification algorithm that combines predictions from multiple decision trees.

Requirements:

- Use `RandomForestClassifier`.
- Set `n_estimators=200`.
- Set `random_state=42`.
- No feature scaling is required.
- Fit using training data.
- Generate predictions using testing data.

### Implementation Instructions

Store the models in a simple dictionary.

Iterate through the models to:

1. Train each model.
2. Generate predictions.
3. Store the predictions.
4. Calculate evaluation metrics.
5. Display the evaluation results.

Avoid repeating the same code separately for every model when a simple loop can handle it.

Do not add unnecessary hyperparameter tuning or complicated model optimisation.

### Phase 6 Completion Criteria

- [ ] Logistic Regression trained.
- [ ] KNN trained.
- [ ] Random Forest trained.
- [ ] All models use the same training and testing split.
- [ ] Predictions generated successfully.

---

## PHASE 7 — Model Evaluation

Create a Markdown heading:

`## 7. Model Evaluation`

Evaluate all three classifiers using the same testing dataset.

### Step 7.1: Accuracy Score

Use:

```python
accuracy_score()
```

Accuracy measures the proportion of correctly classified test samples.

Calculate accuracy separately for every model.

### Step 7.2: Precision

Use:

```python
precision_score()
```

Use:

```python
average="macro"
```

Explain that precision measures how many samples predicted as a particular class actually belong to that class.

### Step 7.3: Recall

Use:

```python
recall_score()
```

Use macro averaging.

Explain that recall measures how many actual samples of a particular class were correctly identified.

### Step 7.4: F1-Score

Use:

```python
f1_score()
```

Use macro averaging.

Explain that F1-score is the harmonic mean of precision and recall.

Use `zero_division=0` where appropriate to ensure metrics are handled safely.

### Step 7.5: Classification Report

Generate a classification report for each model using:

```python
classification_report()
```

The report must display:

- Precision
- Recall
- F1-score
- Support

Show the results for:

- Setosa
- Versicolor
- Virginica

Also include macro and weighted averages.

Use the actual species names instead of displaying only numeric class labels.

### Step 7.6: Confusion Matrix

Generate a separate confusion matrix for every model.

Use:

```python
confusion_matrix()
```

Visualise each matrix using either Seaborn heatmaps or Scikit-learn's `ConfusionMatrixDisplay`.

Requirements:

- Actual classes on one axis.
- Predicted classes on the other axis.
- Clear species labels.
- Readable annotations.
- Meaningful title.

Save each confusion matrix in:

`outputs/figures/`

Use descriptive filenames, for example:

```text
confusion_matrix_logistic_regression.png
confusion_matrix_knn.png
confusion_matrix_random_forest.png
```

Explain how to interpret the diagonal and off-diagonal values.

### Step 7.7: Create a Model Comparison Table

Create a single Pandas DataFrame comparing all three models.

Expected columns:

| Model | Accuracy | Precision (Macro) | Recall (Macro) | F1-score (Macro) |
|---|---:|---:|---:|---:|
| Logistic Regression | Actual value | Actual value | Actual value | Actual value |
| KNN | Actual value | Actual value | Actual value | Actual value |
| Random Forest | Actual value | Actual value | Actual value | Actual value |

Use actual calculated values.

Format metric values to four decimal places for readability.

Save the table as:

`outputs/metrics/model_comparison.csv`

### Phase 7 Completion Criteria

- [ ] Accuracy calculated for every model.
- [ ] Precision calculated for every model.
- [ ] Recall calculated for every model.
- [ ] F1-score calculated for every model.
- [ ] Classification reports generated.
- [ ] Confusion matrices generated and saved.
- [ ] Model comparison table created and saved.

---

## PHASE 8 — Best Model Selection and Conclusion

Create a Markdown heading:

`## 8. Best Model Selection`

### Step 8.1: Identify the Best Model

Identify the best-performing classifier from the evaluation results.

Use:

1. Test accuracy as the primary comparison metric.
2. Macro F1-score as the tie-breaker.

If models perform equally, explain the tie and avoid presenting a difference that is not supported by the results.

Do not assume that a particular model will always win.

### Step 8.2: Explain Why It Is the Best Model

Discuss:

- Its accuracy.
- Its precision.
- Its recall.
- Its macro F1-score.
- Its confusion matrix.
- How consistently it classifies all three flower species.

Explain why the selected model performs better than or comparably to the other models on this particular test split.

Do not claim that the model is universally superior.

### Step 8.3: Final Conclusion

Write a short, professional conclusion covering:

1. What the project was designed to achieve.
2. What dataset was used.
3. What EDA revealed.
4. Which features were most useful.
5. Which algorithms were compared.
6. Which model performed best on the test data.
7. What was learned from the project.

Also mention that this is a small, well-known educational dataset, so the results should not be treated as proof of performance on every real-world flower dataset.

Save a short best-model summary in:

`outputs/metrics/best_model_summary.txt`

### Phase 8 Completion Criteria

- [ ] Best model selected from actual results.
- [ ] Selection justified using evaluation metrics.
- [ ] Conclusion written.
- [ ] Summary saved to the metrics folder.

---

## PHASE 9 — README Documentation

Create a professional `README.md` in the project root.

It should contain:

### 1. Project Title

Iris Flower Classification Using Machine Learning.

### 2. Project Description

Explain the objective and the three species being predicted.

### 3. Dataset Information

Mention:

- Built-in Scikit-learn Iris dataset.
- 150 samples.
- 4 numerical input features.
- 3 flower species.
- No external dataset download required.

### 4. Technologies Used

List:

- Python
- Jupyter Notebook
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Seaborn

### 5. Project Structure

Show the actual directory structure.

### 6. Installation Instructions

Explain how to:

- Clone or open the project.
- Create a virtual environment.
- Activate the environment.
- Install requirements.

Provide Windows commands as the primary instructions and Linux/macOS commands where useful.

### 7. How to Run

Explain how to launch Jupyter Notebook:

```bash
jupyter notebook
```

Then open:

```text
notebooks/01_iris_flower_classification.ipynb
```

Explain that the notebook cells should be executed from top to bottom.

### 8. Machine Learning Workflow

Briefly explain:

- Data loading.
- EDA.
- Visualisation.
- Feature selection discussion.
- Data splitting.
- Model training.
- Model evaluation.
- Best model selection.

### 9. Results

Refer to the generated model comparison table and evaluation visualisations.

Include actual results only after executing the notebook.

### 10. Conclusion

Provide a short summary of the project's outcome.

Keep the README informative and easy to understand. Do not unnecessarily exaggerate the project's complexity or performance.

---

## PHASE 10 — Final Testing and End-to-End Validation

This phase is mandatory.

Do not consider the project complete simply because the files have been created.

### Step 10.1: Validate the Folder Structure

Check that all required folders and files exist.

### Step 10.2: Validate Dependencies

Verify that all imports work in the selected Python environment.

If an import fails, install or resolve the missing dependency.

### Step 10.3: Execute the Entire Notebook

Execute every notebook cell in order using the correct Jupyter kernel.

Use Jupyter's execution tooling, such as `nbconvert --execute`, where available.

Ensure:

- No cell produces an unhandled exception.
- No undefined variable is referenced.
- No cells depend on being executed out of order.
- All visualisations render.
- All files save to the correct output directories.
- All model metrics are generated.

Keep the notebook's useful execution outputs so the project can be inspected without immediately rerunning every cell.

### Step 10.4: Verify the Outputs

Confirm that the following files are generated:

```text
outputs/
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

If filenames are adjusted, ensure the README and notebook are consistent with the actual filenames.

### Step 10.5: Final Code Quality Check

Review the notebook and documentation.

Make sure:

- Code is readable and consistently formatted.
- Markdown explanations are understandable to a beginner.
- No unnecessary code is present.
- No unused imports remain.
- There are no hardcoded or fabricated evaluation results.
- No personal machine-specific paths are present.
- No unnecessary external dependencies are introduced.
- No duplicate or redundant implementation exists.

### Phase 10 Completion Criteria

- [ ] Entire notebook executes successfully.
- [ ] All visualisations are generated.
- [ ] All evaluation results are saved.
- [ ] README instructions work.
- [ ] Project structure is correct.
- [ ] No outstanding execution errors remain.

---

# 5. Important Machine Learning Implementation Rules

These rules must be followed throughout the project.

### A. Prevent Data Leakage

Use a train/test split before fitting preprocessing steps.

For Logistic Regression and KNN, use Scikit-learn Pipelines containing `StandardScaler` followed by the classifier.

Never fit the scaler on the complete dataset before splitting.

### B. Maintain Reproducibility

Use:

```python
random_state=42
```

for the train/test split and relevant models.

Use stratification while splitting the data.

### C. Avoid Unnecessary Complexity

This is an introductory machine learning project.

Do not introduce:

- Neural networks.
- Deep learning.
- Hyperparameter optimisation frameworks.
- Complex feature engineering.
- Unnecessary APIs.
- Web interfaces.
- Database integration.
- Deployment infrastructure.

### D. Keep the Notebook Understandable

Every major section should follow this pattern:

1. Markdown heading.
2. Brief explanation of the concept.
3. Python code.
4. Output.
5. Short interpretation of the output.

A beginner should be able to understand the entire machine learning workflow by reading the notebook from top to bottom.

### E. Use Actual Evaluation Results

Do not manually enter accuracy scores or expected results.

Calculate all metrics from the model predictions.

The best model must be selected dynamically from the generated comparison table.

---

# 6. Final Deliverables

The project is considered complete only when all the following deliverables exist and work correctly.

| Deliverable | Expected file |
|---|---|
| Main ML implementation | `notebooks/01_iris_flower_classification.ipynb` |
| Project documentation | `README.md` |
| Dependencies | `requirements.txt` |
| Dataset explanation | `data/README.md` |
| Pairplot | `outputs/figures/iris_pairplot.png` |
| Boxplots | `outputs/figures/iris_boxplots.png` |
| Model confusion matrices | `outputs/figures/` |
| Model comparison | `outputs/metrics/model_comparison.csv` |
| Best model summary | `outputs/metrics/best_model_summary.txt` |

---

# 7. Final Instructions to Antigravity

Work through all ten development phases in order.

Do not skip phases.

Do not stop after creating the folder structure or writing the notebook. Complete the implementation, install the dependencies where necessary, execute the notebook, and validate all generated files.

Prioritise simplicity, correctness, readability, and reproducibility over unnecessary sophistication.

Once the project is complete, provide a final summary containing:

1. The project folder location.
2. The files created.
3. The libraries used.
4. The machine learning models trained.
5. The actual evaluation results of all models.
6. The best-performing model and why it was selected.
7. Confirmation that the complete notebook was executed successfully.
8. Any remaining issues, if applicable.

**Final success condition:** The project must be ready for submission, easy for a beginner to understand, and runnable end-to-end by following the README instructions.