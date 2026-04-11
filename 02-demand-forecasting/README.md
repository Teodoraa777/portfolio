# Demand Forecasting for Retail Inventory Optimization

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.5-orange?logo=scikitlearn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-2.0-green)
![statsmodels](https://img.shields.io/badge/statsmodels-0.14-red)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

## Business Context

Retail businesses face a persistent challenge: **overstocking ties up capital** while **understocking leads to lost sales**. Accurate demand forecasting is the foundation of inventory optimization, enabling retailers to balance carrying costs against stockout risk.

This project builds and compares three forecasting approaches on three years of daily retail sales data, demonstrating how statistical and machine-learning models can reduce forecast error and support data-driven replenishment decisions.

## Key Result

| Model | MAPE | RMSE |
|-------|------|------|
| ARIMA(1,1,1) | ~8-9% | -- |
| SARIMA(1,1,1)(1,1,1,7) | **~6.3%** | -- |
| XGBoost (lag + calendar features) | ~7-8% | -- |

**SARIMA captures weekly seasonality natively and achieves the lowest forecast error at approximately 6.3% MAPE on the 90-day test set.**

## Methodology

1. **Exploratory Data Analysis** -- Trend decomposition, stationarity testing (Augmented Dickey-Fuller), autocorrelation analysis.
2. **ARIMA(1,1,1)** -- Baseline univariate model capturing trend and short-term autocorrelation.
3. **SARIMA(1,1,1)(1,1,1,7)** -- Extends ARIMA with weekly seasonal component (period=7) to capture day-of-week patterns.
4. **XGBoost with engineered features** -- Lag features, rolling statistics, and calendar indicators fed into a gradient boosting regressor.

## Project Structure

```
02-demand-forecasting/
├── README.md
├── data/
│   ├── generate_data.py        # Synthetic data generation (seed=123)
│   ├── data_dictionary.md      # Column descriptions
│   └── retail_sales.csv        # Generated dataset
├── src/
│   ├── __init__.py
│   ├── config.py               # Constants and parameters
│   ├── features.py             # Feature engineering functions
│   ├── models.py               # Model fitting functions
│   └── evaluate.py             # Metrics and plotting
├── notebooks/
│   ├── create_notebooks.py     # Generates .ipynb files
│   ├── 01_eda.ipynb            # Time series EDA
│   └── 02_modeling.ipynb       # Model training and comparison
└── results/
```

## Quick Start

```bash
# Generate synthetic data
python data/generate_data.py

# Generate notebooks
python notebooks/create_notebooks.py

# Run notebooks
jupyter notebook notebooks/
```

## Data

Synthetic daily retail sales data spanning 2021-01-01 to 2023-12-31 (1,095 days). The data generator produces realistic patterns including:

- **Linear trend**: ~2% annual growth
- **Weekly seasonality**: Weekend sales are ~1.3x weekday sales
- **Annual seasonality**: Holiday surge in November-December (1.5x) and summer peak in July (1.2x)
- **Multiplicative noise**: Controlled random variation

## Dependencies

- pandas, numpy
- statsmodels (ARIMA, SARIMA, seasonal decomposition, ADF test)
- xgboost
- scikit-learn
- matplotlib, seaborn
