"""Model fitting functions for time series demand forecasting."""

import warnings
import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.statespace.sarimax import SARIMAX
from xgboost import XGBRegressor


def fit_arima(series: pd.Series,
              order: tuple = (1, 1, 1)) -> object:
    """Fit an ARIMA model to a time series.

    Parameters
    ----------
    series : pd.Series
        Time series of sales values (with datetime index or integer index).
    order : tuple
        (p, d, q) order of the ARIMA model.

    Returns
    -------
    statsmodels ARIMAResults
        Fitted ARIMA model.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = ARIMA(series, order=order)
        result = model.fit()
    return result


def fit_sarima(series: pd.Series,
               order: tuple = (1, 1, 1),
               seasonal_order: tuple = (1, 1, 1, 7)) -> object:
    """Fit a SARIMA model to a time series.

    Parameters
    ----------
    series : pd.Series
        Time series of sales values.
    order : tuple
        (p, d, q) non-seasonal order.
    seasonal_order : tuple
        (P, D, Q, s) seasonal order. s=7 for weekly seasonality.

    Returns
    -------
    statsmodels SARIMAXResults
        Fitted SARIMA model.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = SARIMAX(series, order=order, seasonal_order=seasonal_order,
                        enforce_stationarity=False, enforce_invertibility=False)
        result = model.fit(disp=False, maxiter=500)
    return result


def fit_xgboost_ts(X_train: pd.DataFrame,
                    y_train: pd.Series,
                    params: dict = None) -> XGBRegressor:
    """Fit an XGBoost regressor for time series forecasting.

    Parameters
    ----------
    X_train : pd.DataFrame
        Training features (lag, rolling, calendar features).
    y_train : pd.Series
        Training target values.
    params : dict, optional
        XGBoost hyperparameters. Uses defaults from config if None.

    Returns
    -------
    XGBRegressor
        Fitted XGBoost model.
    """
    from src.config import XGBOOST_PARAMS

    if params is None:
        params = XGBOOST_PARAMS.copy()

    model = XGBRegressor(**params)
    model.fit(X_train, y_train, verbose=False)
    return model
