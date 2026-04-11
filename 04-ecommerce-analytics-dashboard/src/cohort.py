"""
Cohort Retention Analysis Module.

Builds cohort matrices and computes retention rates from order data.
"""

import pandas as pd
import numpy as np


class CohortAnalyzer:
    """Analyze customer retention through cohort analysis."""

    def build_cohort_matrix(
        self, orders_df: pd.DataFrame, period: str = "M"
    ) -> pd.DataFrame:
        """
        Build a cohort matrix showing customer counts per cohort per period.

        Parameters
        ----------
        orders_df : pd.DataFrame
            Must contain columns: customer_id, order_date.
            Only completed orders are used.
        period : str
            Grouping period ('M' for monthly, 'Q' for quarterly). Default 'M'.

        Returns
        -------
        pd.DataFrame
            Index: cohort period, Columns: period offset (0, 1, 2, ...),
            Values: number of unique customers.
        """
        df = orders_df.copy()
        df["order_date"] = pd.to_datetime(df["order_date"])

        # Filter to completed orders
        if "order_status" in df.columns:
            df = df[df["order_status"] == "completed"]

        # Assign order period
        df["order_period"] = df["order_date"].dt.to_period(period)

        # Determine each customer's cohort (first purchase period)
        df["cohort"] = df.groupby("customer_id")["order_period"].transform("min")

        # Compute the period offset from cohort
        df["period_offset"] = (df["order_period"] - df["cohort"]).apply(
            lambda x: x.n if hasattr(x, "n") else 0
        )

        # Build the cohort matrix
        cohort_matrix = (
            df.groupby(["cohort", "period_offset"])["customer_id"]
            .nunique()
            .reset_index()
            .pivot(index="cohort", columns="period_offset", values="customer_id")
            .fillna(0)
            .astype(int)
        )

        cohort_matrix.index = cohort_matrix.index.astype(str)
        return cohort_matrix

    def compute_retention(self, cohort_matrix: pd.DataFrame) -> pd.DataFrame:
        """
        Convert a cohort matrix into retention rates.

        Parameters
        ----------
        cohort_matrix : pd.DataFrame
            Output of build_cohort_matrix().

        Returns
        -------
        pd.DataFrame
            Same shape as input, values are retention rates (0.0 -- 1.0).
        """
        retention = cohort_matrix.div(cohort_matrix.iloc[:, 0], axis=0)
        retention = retention.round(4)
        return retention
