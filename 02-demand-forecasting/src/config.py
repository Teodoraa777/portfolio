"""Configuration constants for the demand forecasting project."""

import os

# --- Reproducibility ---
SEED = 123

# --- Paths ---
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
RESULTS_DIR = os.path.join(PROJECT_ROOT, "results")
DATA_PATH = os.path.join(DATA_DIR, "retail_sales.csv")

# --- Train/test split ---
TEST_DAYS = 90  # Last 90 days as test set

# --- Model parameters ---
ARIMA_ORDER = (1, 1, 1)
SARIMA_ORDER = (1, 1, 1)
SARIMA_SEASONAL_ORDER = (1, 1, 1, 7)  # Weekly seasonality

# --- Feature engineering ---
LAG_FEATURES = [1, 2, 3, 7, 14, 21, 28]
ROLLING_WINDOWS = [7, 14, 28]

# --- XGBoost parameters ---
XGBOOST_PARAMS = {
    "n_estimators": 300,
    "max_depth": 5,
    "learning_rate": 0.05,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "random_state": SEED,
}
