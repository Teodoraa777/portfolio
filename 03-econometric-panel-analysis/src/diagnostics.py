"""Diagnostic tests and regression table formatting for panel models."""

import pandas as pd


def regression_table(models: dict) -> pd.DataFrame:
    """
    Create a Stata-style regression comparison table.

    Parameters
    ----------
    models : dict of {name: fitted_result}

    Returns
    -------
    DataFrame with coefficients, std errors, significance stars, and fit stats.
    """
    rows = {}
    stats_rows = {}

    for name, result in models.items():
        for var in result.params.index:
            if var not in rows:
                rows[var] = {}
            coef = result.params[var]
            se = result.std_errors[var]
            pval = result.pvalues[var]

            stars = ""
            if pval < 0.01:
                stars = "***"
            elif pval < 0.05:
                stars = "**"
            elif pval < 0.1:
                stars = "*"

            rows[var][f"{name}_coef"] = f"{coef:.4f}{stars}"
            rows[var][f"{name}_se"] = f"({se:.4f})"

        stats_rows[name] = {
            "R-squared": f"{result.rsquared:.4f}",
            "N": str(int(result.nobs)),
            "Entities": str(getattr(result, "entity_info", {}).get("total", "-")),
        }

    # Build output
    all_vars = list(rows.keys())
    model_names = list(models.keys())

    output_rows = []
    for var in all_vars:
        coef_row = {"Variable": var}
        se_row = {"Variable": ""}
        for name in model_names:
            coef_row[name] = rows[var].get(f"{name}_coef", "")
            se_row[name] = rows[var].get(f"{name}_se", "")
        output_rows.append(coef_row)
        output_rows.append(se_row)

    # Add stats
    for stat in ["R-squared", "N", "Entities"]:
        stat_row = {"Variable": stat}
        for name in model_names:
            stat_row[name] = stats_rows.get(name, {}).get(stat, "")
        output_rows.append(stat_row)

    return pd.DataFrame(output_rows).set_index("Variable")
