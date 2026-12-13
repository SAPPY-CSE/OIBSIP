# Data Directory

## Dataset Information

This project uses the **Iris dataset** provided directly by Scikit-learn.

```python
from sklearn.datasets import load_iris
iris = load_iris(as_frame=True)
```

**No external dataset download is required.**

The dataset is loaded programmatically inside the Jupyter Notebook. There is no need to store a separate CSV file in this directory.

### Dataset Summary

| Property         | Value                                        |
|------------------|----------------------------------------------|
| Source           | `sklearn.datasets.load_iris()`               |
| Total Samples    | 150                                          |
| Features         | 4 (sepal length, sepal width, petal length, petal width) |
| Target Classes   | 3 (Setosa, Versicolor, Virginica)            |
| Missing Values   | None                                         |

