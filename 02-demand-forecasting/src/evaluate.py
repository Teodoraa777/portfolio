"""Evaluation metrics and plotting functions for demand forecasting."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate Mean Absolute Percentage Error.

    Parameters
    ----------
    y_true : array-like
        Actual values.
    y_pred : array-like
        Predicted values.

    Returns
    -------
    float
        MAPE as a percentage (e.g., 6.3 means 6.3%).
    """
    y_true, y_pred = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    # Avoid division by zero
    mask = y_true != 0
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100)


def rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate Root Mean Squared Error.

    Parameters
    ----------
    y_true : array-like
        Actual values.
    y_pred : array-like
        Predicted values.

    Returns
    -------
    float
        RMSE value.
    """
    y_true, y_pred = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate Mean Absolute Error.

    Parameters
    ----------
    y_true : array-like
        Actual values.
    y_pred : array-like
        Predicted values.

    Returns
    -------
    float
        MAE value.
    """
    y_true, y_pred = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    return float(np.mean(np.abs(y_true - y_pred)))


def plot_forecast(y_true: pd.Series, y_pred: np.ndarray,
                  title: str = "Forecast vs Actuals",
                  dates: pd.DatetimeIndex = None) -> None:
    """Plot forecast against actual values.

    Parameters
    ----------
    y_true : pd.Series or array-like
        Actual values.
    y_pred : array-like
        Predicted values.
    title : str
        Plot title.
    dates : pd.DatetimeIndex, optional
        Date index for the x-axis. If None, uses integer index.
    """
    fig, ax = plt.subplots(figsize=(14, 5))

    x = dates if dates is not None else range(len(y_true))

    ax.plot(x, y_true, label="Actual", color="#2E86AB", linewidth=1.5)
    ax.plot(x, y_pred, label="Forecast", color="#E74C3C", linewidth=1.5,
            linestyle="--")
    ax.fill_between(x, y_true, y_pred, alpha=0.15, color="#E74C3C")

    ax.set_title(title, fontsize=14)
    ax.set_xlabel("Date" if dates is not None else "Day")
    ax.set_ylabel("Sales (units)")
    ax.legend()
    plt.tight_layout()
    plt.show()


def model_comparison_table(results: dict) -> pd.DataFrame:
    """Create a comparison table of model metrics.

    Parameters
    ----------
    results : dict
        Dictionary with model names as keys and dicts of
        {'mape': float, 'rmse': float, 'mae': float} as values.

    Returns
    -------
    pd.DataFrame
        Formatted comparison table.
    """
    df = pd.DataFrame(results).T
    df.index.name = "Model"
    df.columns = [c.upper() for c in df.columns]
    return df.round(2)
