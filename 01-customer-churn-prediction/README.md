# Customer Churn Prediction

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3-orange?logo=scikit-learn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-2.0-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

Predicting customer churn for a telecom company using machine learning. The project identifies which subscribers are most likely to cancel their service and surfaces the key drivers behind that decision, enabling targeted retention campaigns.

---

## Business Context

Customer churn is one of the largest revenue risks in subscription-based industries. Acquiring a new customer costs 5-7x more than retaining an existing one. This project builds a predictive model that:

- **Flags at-risk customers** before they churn, giving retention teams a 30-day action window.
- **Quantifies risk factors** (contract type, monthly charges, internet service) so marketing can design targeted offers.
- **Prioritizes outreach** by ranking customers by churn probability, maximizing ROI on retention spend.

## Dataset

Synthetic telecom dataset modeled after the [Kaggle Telco Customer Churn](https://www.kaggle.com/blastchar/telco-customer-churn) dataset. Generated with realistic statistical relationships between features and the churn target.

| Property | Value |
|----------|-------|
| Rows | 7,043 |
| Features | 20 |
| Target | `Churn` (binary) |
| Churn rate | ~26.5% |

To generate the dataset:

```bash
python data/generate_data.py
```

## Methodology

```
Raw Data --> EDA --> Feature Engineering --> Model Training --> Evaluation --> SHAP Explainability
```

1. **Exploratory Data Analysis** - Distribution analysis, correlation heatmaps, churn rate by segment.
2. **Feature Engineering** - Interaction features, one-hot encoding, standard scaling for numeric variables.
3. **Modeling** - Three classifiers compared on the same train/test split:
   - Logistic Regression (baseline)
   - Random Forest
   - XGBoost (gradient boosting)
4. **Evaluation** - Precision, recall, F1-score, AUC-ROC, confusion matrices.
5. **Explainability** - SHAP values to understand feature importance at global and local levels.

## Results

| Model | Accuracy | Precision | Recall | F1-Score | AUC-ROC |
|-------|----------|-----------|--------|----------|---------|
| Logistic Regression | ~0.80 | ~0.65 | ~0.57 | ~0.61 | ~0.85 |
| Random Forest | ~0.79 | ~0.63 | ~0.50 | ~0.56 | ~0.83 |
| **XGBoost** | **~0.83** | **~0.70** | **~0.63** | **~0.66** | **~0.91** |

> Exact values depend on the data generation seed. XGBoost consistently achieves the highest AUC-ROC.

### Key Churn Drivers (SHAP)

1. **Contract type** - Month-to-month contracts have 3-4x higher churn than long-term contracts.
2. **Tenure** - Customers with < 12 months tenure are the highest risk segment.
3. **Monthly charges** - Higher charges correlate with higher churn, especially without bundled services.
4. **Internet service type** - Fiber optic customers churn more than DSL, possibly due to competitive alternatives.
5. **Tech support** - Customers without tech support are significantly more likely to churn.

## Project Structure

```
01-customer-churn-prediction/
├── README.md
├── data/
│   ├── generate_data.py        # Synthetic data generator
│   ├── data_dictionary.md      # Column descriptions
│   └── telco_churn.csv         # Generated dataset (after running generator)
├── notebooks/
│   ├── 01_eda.ipynb            # Exploratory data analysis
│   └── 02_modeling.ipynb       # Model training and evaluation
├── src/
│   ├── __init__.py
│   ├── config.py               # Project constants and paths
│   ├── features.py             # Data loading and feature engineering
│   ├── model.py                # Model training functions
│   └── evaluate.py             # Evaluation metrics and plots
└── results/
    └── .gitkeep
```

## How to Run

### Prerequisites

```bash
pip install pandas numpy scikit-learn xgboost shap matplotlib seaborn nbformat
```

### 1. Generate the dataset

```bash
cd 01-customer-churn-prediction
python data/generate_data.py
```

### 2. Run the notebooks

```bash
jupyter notebook notebooks/01_eda.ipynb
jupyter notebook notebooks/02_modeling.ipynb
```

### 3. Or run modeling from the command line

```python
import sys
sys.path.insert(0, ".")

from src.features import load_and_clean, encode_categoricals, create_interaction_features, split_data
from src.model import train_logistic_regression, train_random_forest, train_xgboost
from src.evaluate import classification_report_df

df = load_and_clean()
df = encode_categoricals(df)
df = create_interaction_features(df)
X_train, X_test, y_train, y_test = split_data(df)

model = train_xgboost(X_train, y_train)
report = classification_report_df(model, X_test, y_test)
print(report)
```

## Tech Stack

- **Python 3.10+**
- **pandas / NumPy** - Data manipulation
- **scikit-learn** - Preprocessing, Logistic Regression, Random Forest, evaluation metrics
- **XGBoost** - Gradient boosting classifier
- **SHAP** - Model explainability
- **Matplotlib / Seaborn** - Visualization
