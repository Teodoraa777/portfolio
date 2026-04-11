"""Model training functions for churn prediction."""

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

from .config import LR_PARAMS, RF_PARAMS, XGB_PARAMS


def train_logistic_regression(X_train, y_train, **kwargs):
    """
    Train a logistic regression model.

    Parameters
    ----------
    X_train : Feature matrix (training set).
    y_train : Target vector (training set).
    **kwargs : Override any default hyper-parameter from config.LR_PARAMS.

    Returns
    -------
    Fitted LogisticRegression estimator.
    """
    params = {**LR_PARAMS, **kwargs}
    model = LogisticRegression(**params)
    model.fit(X_train, y_train)
    return model


def train_random_forest(X_train, y_train, **kwargs):
    """
    Train a Random Forest classifier.

    Parameters
    ----------
    X_train : Feature matrix (training set).
    y_train : Target vector (training set).
    **kwargs : Override any default hyper-parameter from config.RF_PARAMS.

    Returns
    -------
    Fitted RandomForestClassifier estimator.
    """
    params = {**RF_PARAMS, **kwargs}
    model = RandomForestClassifier(**params)
    model.fit(X_train, y_train)
    return model


def train_xgboost(X_train, y_train, **kwargs):
    """
    Train an XGBoost classifier.

    Parameters
    ----------
    X_train : Feature matrix (training set).
    y_train : Target vector (training set).
    **kwargs : Override any default hyper-parameter from config.XGB_PARAMS.

    Returns
    -------
    Fitted XGBClassifier estimator.
    """
    params = {**XGB_PARAMS, **kwargs}
    model = XGBClassifier(**params)
    model.fit(X_train, y_train, verbose=False)
    return model
