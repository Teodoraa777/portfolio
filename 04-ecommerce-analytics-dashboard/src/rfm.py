"""
RFM (Recency, Frequency, Monetary) Analysis Module.

Provides customer segmentation based on purchase behavior.
"""

import pandas as pd
import numpy as np


class RFMAnalyzer:
    """Compute RFM scores and segment customers."""

    # Segment mapping based on R, F, M score combinations
    SEGMENT_MAP = {
        "Champions": lambda r, f, m: (r >= 4) & (f >= 4) & (m >= 4),
        "Loyal": lambda r, f, m: (f >= 3) & (m >= 3) & ~((r >= 4) & (f >= 4) & (m >= 4)),
        "Potential Loyalists": lambda r, f, m: (r >= 3) & (f >= 2) & (f < 3),
        "Recent Customers": lambda r, f, m: (r >= 4) & (f <= 2),
        "Promising": lambda r, f, m: (r >= 3) & (r < 4) & (f <= 2),
        "Need Attention": lambda r, f, m: (r >= 2) & (r < 3) & (f >= 2) & (f < 4),
        "About to Sleep": lambda r, f, m: (r >= 2) & (r < 3) & (f < 2),
        "At Risk": lambda r, f, m: (r < 3) & (f >= 3),
        "Hibernating": lambda r, f, m: (r < 2) & (f < 2) & (m >= 2),
        "Lost": lambda r, f, m: (r < 2) & (f < 2) & (m < 2),
    }

    def compute_rfm(
        self,
        orders_df: pd.DataFrame,
        reference_date: str | pd.Timestamp | None = None,
    ) -> pd.DataFrame:
        """
        Compute raw RFM metrics for each customer.

        Parameters
        ----------
        orders_df : pd.DataFrame
            Must contain columns: customer_id, order_date, total_amount.
            Only completed orders are used.
        reference_date : str or pd.Timestamp, optional
            Date to compute recency from. Defaults to max(order_date) + 1 day.

        Returns
        -------
        pd.DataFrame
            Columns: customer_id, recency, frequency, monetary
        """
        df = orders_df.copy()
        df["order_date"] = pd.to_datetime(df["order_date"])

        # Filter to completed orders only
        if "order_status" in df.columns:
            df = df[df["order_status"] == "completed"]

        if reference_date is None:
            reference_date = df["order_date"].max() + pd.Timedelta(days=1)
        else:
            reference_date = pd.to_datetime(reference_date)

        rfm = (
            df.groupby("customer_id")
            .agg(
                recency=("order_date", lambda x: (reference_date - x.max()).days),
                frequency=("order_id", "count"),
                monetary=("total_amount", "sum"),
            )
            .reset_index()
        )
        rfm["monetary"] = rfm["monetary"].round(2)
        return rfm

    def score_rfm(self, rfm_df: pd.DataFrame, n_bins: int = 5) -> pd.DataFrame:
        """
        Assign 1--n_bins scores to each RFM dimension.

        Parameters
        ----------
        rfm_df : pd.DataFrame
            Output of compute_rfm().
        n_bins : int
            Number of score bins (default 5).

        Returns
        -------
        pd.DataFrame
            Original columns plus R_score, F_score, M_score.
        """
        scored = rfm_df.copy()

        # Recency: lower is better, so reverse the labels
        scored["R_score"] = pd.qcut(
            scored["recency"], q=n_bins, labels=range(n_bins, 0, -1), duplicates="drop"
        ).astype(int)

        # Frequency & Monetary: higher is better
        scored["F_score"] = pd.qcut(
            scored["frequency"].rank(method="first"),
            q=n_bins,
            labels=range(1, n_bins + 1),
            duplicates="drop",
        ).astype(int)

        scored["M_score"] = pd.qcut(
            scored["monetary"].rank(method="first"),
            q=n_bins,
            labels=range(1, n_bins + 1),
            duplicates="drop",
        ).astype(int)

        scored["RFM_score"] = scored["R_score"] + scored["F_score"] + scored["M_score"]
        return scored

    def segment_customers(self, scored_df: pd.DataFrame) -> pd.DataFrame:
        """
        Assign human-readable segment labels based on RFM scores.

        Parameters
        ----------
        scored_df : pd.DataFrame
            Output of score_rfm().

        Returns
        -------
        pd.DataFrame
            Original columns plus 'segment'.
        """
        result = scored_df.copy()
        result["segment"] = "Other"

        r = result["R_score"]
        f = result["F_score"]
        m = result["M_score"]

        for segment_name, condition_fn in self.SEGMENT_MAP.items():
            mask = condition_fn(r, f, m) & (result["segment"] == "Other")
            result.loc[mask, "segment"] = segment_name

        return result
