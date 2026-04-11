"""
Customer Lifetime Value (CLV) Module.

Simple CLV estimation based on historical purchase data.
"""

import pandas as pd
import numpy as np


def compute_clv_simple(
    orders_df: pd.DataFrame, margin: float = 0.3
) -> pd.DataFrame:
    """
    Compute a simple CLV estimate per customer.

    CLV = total_revenue * margin

    Parameters
    ----------
    orders_df : pd.DataFrame
        Must contain columns: customer_id, order_date, total_amount, order_status.
    margin : float
        Profit margin applied to revenue (default 0.3 = 30%).

    Returns
    -------
    pd.DataFrame
        Columns: customer_id, total_revenue, n_orders, avg_order_value,
        customer_lifespan_days, clv
    """
    df = orders_df.copy()
    df["order_date"] = pd.to_datetime(df["order_date"])

    # Filter to completed orders
    if "order_status" in df.columns:
        df = df[df["order_status"] == "completed"]

    agg = df.groupby("customer_id").agg(
        total_revenue=("total_amount", "sum"),
        n_orders=("order_id", "count"),
        first_order=("order_date", "min"),
        last_order=("order_date", "max"),
    ).reset_index()

    agg["avg_order_value"] = (agg["total_revenue"] / agg["n_orders"]).round(2)
    agg["customer_lifespan_days"] = (agg["last_order"] - agg["first_order"]).dt.days
    agg["clv"] = (agg["total_revenue"] * margin).round(2)

    return agg[["customer_id", "total_revenue", "n_orders", "avg_order_value",
                "customer_lifespan_days", "clv"]]


def segment_by_clv(clv_df: pd.DataFrame, n_tiers: int = 4) -> pd.DataFrame:
    """
    Segment customers into CLV tiers.

    Parameters
    ----------
    clv_df : pd.DataFrame
        Output of compute_clv_simple().
    n_tiers : int
        Number of tiers (default 4).

    Returns
    -------
    pd.DataFrame
        Original columns plus 'clv_tier'.
    """
    tier_labels = {
        4: ["Bronze", "Silver", "Gold", "Platinum"],
        3: ["Bronze", "Silver", "Gold"],
        5: ["Bronze", "Silver", "Gold", "Platinum", "Diamond"],
    }
    labels = tier_labels.get(n_tiers, [f"Tier_{i+1}" for i in range(n_tiers)])

    result = clv_df.copy()
    result["clv_tier"] = pd.qcut(
        result["clv"].rank(method="first"),
        q=n_tiers,
        labels=labels,
        duplicates="drop",
    )
    return result
