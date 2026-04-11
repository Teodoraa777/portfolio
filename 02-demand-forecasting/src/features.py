"""Feature engineering functions for time series demand forecasting."""

import pandas as pd
import numpy as np
from typing import List, Tuple


def create_lag_features(df: pd.DataFrame, lags: List[int],
                        target_col: str = "sales") -> pd.DataFrame:
    """Create lagged versions of the target variable.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame with a target column.
    lags : list of int
        Lag periods to create (e.g., [1, 7, 14]).
    target_col : str
        Name of the column to lag.

    Returns
    -------
    pd.DataFrame
        DataFrame with new lag columns appended.
    """
    df = df.copy()
    for lag in lags:
        df[f"lag_{lag}"] = df[target_col].shift(lag)
    return df


def create_rolling_features(df: pd.DataFrame, windows: List[int],
                             target_col: str = "sales") -> pd.DataFrame:
    """Create rolling mean and standard deviation features.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame with a target column.
    windows : list of int
        Rolling window sizes (e.g., [7, 14, 28]).
    target_col : str
        Name of the column to compute rolling stats on.

    Returns
    -------
    pd.DataFrame
        DataFrame with rolling mean and std columns appended.
    """
    df = df.copy()
    for w in windows:
        df[f"rolling_mean_{w}"] = df[target_col].shift(1).rolling(window=w).mean()
        df[f"rolling_std_{w}"] = df[target_col].shift(1).rolling(window=w).std()
    return df


def create_calendar_features(df: pd.DataFrame,
                              date_col: str = "date") -> pd.DataFrame:
    """Create calendar-based features from a date column.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame with a date column.
    date_col : str
        Name of the date column.

    Returns
    -------
    pd.DataFrame
        DataFrame with calendar feature columns appended.
    """
    df = df.copy()
    dt = pd.to_datetime(df[date_col])

    df["day_of_week"] = dt.dt.dayofweek      # 0=Mon, 6=Sun
    df["day_of_month"] = dt.dt.day
    df["month"] = dt.dt.month
    df["week_of_year"] = dt.dt.isocalendar().week.astype(int)
    df["is_weekend"] = (dt.dt.dayofweek >= 5).astype(int)
    df["quarter"] = dt.dt.quarter

    # Holiday-season flags
    df["is_holiday_season"] = dt.dt.month.isin([11, 12]).astype(int)
    df["is_summer"] = (dt.dt.month == 7).astype(int)

    return df


def train_test_split_ts(df: pd.DataFrame,
                         test_days: int = 90) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Split time series data into train and test sets chronologically.

    Parameters
    ----------
    df : pd.DataFrame
        Full dataset sorted by date.
    test_days : int
        Number of days to use for the test set (taken from the end).

    Returns
    -------
    tuple of (pd.DataFrame, pd.DataFrame)
        (train_df, test_df)
    """
    split_idx = len(df) - test_days
    train_df = df.iloc[:split_idx].copy()
    test_df = df.iloc[split_idx:].copy()
    return train_df, test_df


def prepare_xgboost_data(df: pd.DataFrame,
                          lags: list,
                          windows: list,
                          target_col: str = "sales",
                          date_col: str = "date") -> pd.DataFrame:
    """Full feature engineering pipeline for XGBoost.

    Parameters
    ----------
    df : pd.DataFrame
        Raw data with date and sales columns.
    lags : list of int
        Lag features to create.
    windows : list of int
        Rolling window sizes.
    target_col : str
        Target column name.
    date_col : str
        Date column name.

    Returns
    -------
    pd.DataFrame
        Feature-engineered DataFrame (rows with NaN from lags/rolling dropped).
    """
    df = df.copy()
    df = create_calendar_features(df, date_col)
    df = create_lag_features(df, lags, target_col)
    df = create_rolling_features(df, windows, target_col)
    df = df.dropna().reset_index(drop=True)
    return df
