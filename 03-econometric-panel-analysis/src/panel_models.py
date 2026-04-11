"""Panel data econometric models using linearmodels."""

import pandas as pd
import numpy as np
from linearmodels.panel import PanelOLS, RandomEffects, PooledOLS
from scipy import stats


def prepare_panel(df: pd.DataFrame, entity_col: str = "country_id",
                  time_col: str = "year") -> pd.DataFrame:
    """Set multi-index for panel data."""
    df = df.copy()
    df = df.set_index([entity_col, time_col])
    return df


def pooled_ols(df: pd.DataFrame, dependent: str, exog_vars: list) -> object:
    """Run Pooled OLS regression (ignoring panel structure)."""
    panel_df = prepare_panel(df) if not isinstance(df.index, pd.MultiIndex) else df
    y = panel_df[dependent]
    X = panel_df[exog_vars]
    from statsmodels.tools import add_constant
    X = add_constant(X)
    model = PooledOLS(y, X)
    return model.fit(cov_type="clustered", cluster_entity=True)


def fixed_effects(df: pd.DataFrame, dependent: str, exog_vars: list) -> object:
    """Run Fixed Effects (Within) estimation."""
    panel_df = prepare_panel(df) if not isinstance(df.index, pd.MultiIndex) else df
    y = panel_df[dependent]
    X = panel_df[exog_vars]
    model = PanelOLS(y, X, entity_effects=True, time_effects=False)
    return model.fit(cov_type="clustered", cluster_entity=True)


def random_effects(df: pd.DataFrame, dependent: str, exog_vars: list) -> object:
    """Run Random Effects estimation."""
    panel_df = prepare_panel(df) if not isinstance(df.index, pd.MultiIndex) else df
    y = panel_df[dependent]
    X = panel_df[exog_vars]
    model = RandomEffects(y, X)
    return model.fit(cov_type="clustered", cluster_entity=True)


def hausman_test(fe_result, re_result) -> dict:
    """
    Perform the Hausman test to choose between FE and RE.

    H0: RE is consistent and efficient (prefer RE)
    H1: RE is inconsistent (prefer FE)
    """
    # Get common coefficients
    common_vars = list(set(fe_result.params.index) & set(re_result.params.index))

    b_fe = fe_result.params[common_vars].values
    b_re = re_result.params[common_vars].values

    V_fe = fe_result.cov[common_vars].loc[common_vars].values
    V_re = re_result.cov[common_vars].loc[common_vars].values

    diff = b_fe - b_re
    V_diff = V_fe - V_re

    try:
        chi2 = float(diff @ np.linalg.inv(V_diff) @ diff)
    except np.linalg.LinAlgError:
        chi2 = float(diff @ np.linalg.pinv(V_diff) @ diff)

    df = len(common_vars)
    p_value = 1 - stats.chi2.cdf(abs(chi2), df)

    decision = "Fixed Effects" if p_value < 0.05 else "Random Effects"

    return {
        "chi2_statistic": round(abs(chi2), 4),
        "degrees_of_freedom": df,
        "p_value": round(p_value, 6),
        "decision": decision,
        "interpretation": (
            f"chi2({df}) = {abs(chi2):.2f}, p = {p_value:.4f}. "
            f"{'Reject H0: prefer Fixed Effects.' if p_value < 0.05 else 'Fail to reject H0: Random Effects is consistent.'}"
        )
    }
