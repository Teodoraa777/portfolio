"""Data loading, cleaning, and feature engineering."""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from .config import (
    DATA_PATH,
    TARGET_COL,
    ID_COL,
    NUMERIC_FEATURES,
    CATEGORICAL_FEATURES,
    SEED,
    TEST_SIZE,
)


def load_and_clean(path: str | None = None) -> pd.DataFrame:
    """
    Load the telco churn CSV and perform basic cleaning.

    Steps:
        1. Read CSV from *path* (defaults to DATA_PATH).
        2. Convert TotalCharges to numeric (coerce errors from blank strings).
        3. Fill missing TotalCharges with median.
        4. Encode binary target: 'Yes' -> 1, 'No' -> 0.
        5. Map SeniorCitizen to string for consistent categorical handling.
    """
    if path is None:
        path = str(DATA_PATH)

    df = pd.read_csv(path)

    # TotalCharges may have blanks for new customers
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    df["TotalCharges"] = df["TotalCharges"].fillna(df["TotalCharges"].median())

    # Encode target
    df[TARGET_COL] = df[TARGET_COL].map({"Yes": 1, "No": 0})

    # Convert SeniorCitizen to string categorical for uniform encoding later
    df["SeniorCitizen"] = df["SeniorCitizen"].astype(str)

    # Fill any remaining NaNs: median for numerics, mode for categoricals
    for col in df.columns:
        if df[col].isna().any():
            if df[col].dtype == object:
                df[col] = df[col].fillna(df[col].mode()[0])
            else:
                df[col] = df[col].fillna(df[col].median())

    return df


def encode_categoricals(df: pd.DataFrame) -> pd.DataFrame:
    """
    One-hot encode all categorical features, dropping the first level
    to avoid multicollinearity.

    Returns a new DataFrame with numeric columns only (plus target).
    """
    cols_to_encode = [c for c in CATEGORICAL_FEATURES if c in df.columns]
    df_encoded = pd.get_dummies(df, columns=cols_to_encode, drop_first=True)

    # Drop customer ID if present (not a feature)
    if ID_COL in df_encoded.columns:
        df_encoded.drop(columns=[ID_COL], inplace=True)

    return df_encoded


def create_interaction_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create interaction features that capture domain-relevant combinations.

    New features:
        - tenure_x_monthly: tenure * MonthlyCharges (total lifetime value proxy)
        - charge_per_month_tenure: MonthlyCharges / log(tenure + 1)
        - is_new_customer: 1 if tenure <= 6
    """
    df = df.copy()

    df["tenure_x_monthly"] = df["tenure"] * df["MonthlyCharges"]

    df["charge_per_month_tenure"] = df["MonthlyCharges"] / (np.log1p(df["tenure"]) + 1e-9)

    df["is_new_customer"] = (df["tenure"] <= 6).astype(int)

    return df


def split_data(
    df: pd.DataFrame,
    target: str = TARGET_COL,
    test_size: float = TEST_SIZE,
    seed: int = SEED,
    scale: bool = True,
) -> tuple:
    """
    Split data into train/test sets and optionally scale numeric features.

    Parameters
    ----------
    df : DataFrame with encoded features and target.
    target : Name of the target column.
    test_size : Fraction for test split.
    seed : Random seed.
    scale : Whether to standard-scale numeric columns.

    Returns
    -------
    X_train, X_test, y_train, y_test : arrays or DataFrames.
    """
    X = df.drop(columns=[target])
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=seed, stratify=y,
    )

    if scale:
        scaler = StandardScaler()
        num_cols = [c for c in NUMERIC_FEATURES if c in X_train.columns]
        # Also scale derived numeric columns
        derived = ["tenure_x_monthly", "charge_per_month_tenure"]
        num_cols += [c for c in derived if c in X_train.columns]

        X_train = X_train.copy()
        X_test = X_test.copy()
        X_train[num_cols] = X_train[num_cols].astype(float)
        X_test[num_cols] = X_test[num_cols].astype(float)
        X_train.loc[:, num_cols] = scaler.fit_transform(X_train[num_cols])
        X_test.loc[:, num_cols] = scaler.transform(X_test[num_cols])

    return X_train, X_test, y_train, y_test
