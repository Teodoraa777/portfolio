"""
Conversion Funnel Analysis Module.

Analyzes conversion rates by acquisition channel and generates funnel visualizations.
"""

import pandas as pd
import plotly.graph_objects as go


def conversion_by_channel(
    orders_df: pd.DataFrame, customers_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Compute conversion metrics aggregated by acquisition channel.

    Parameters
    ----------
    orders_df : pd.DataFrame
        Must contain: customer_id, order_status, total_amount.
    customers_df : pd.DataFrame
        Must contain: customer_id, acquisition_channel.

    Returns
    -------
    pd.DataFrame
        Columns: acquisition_channel, total_customers, customers_with_orders,
        total_orders, completed_orders, total_revenue, conversion_rate, avg_order_value
    """
    # Total customers per channel
    channel_customers = (
        customers_df.groupby("acquisition_channel")["customer_id"]
        .nunique()
        .reset_index(name="total_customers")
    )

    # Merge orders with customer channel
    merged = orders_df.merge(
        customers_df[["customer_id", "acquisition_channel"]],
        on="customer_id",
        how="left",
    )

    # Completed orders stats
    completed = merged[merged["order_status"] == "completed"]

    channel_orders = (
        completed.groupby("acquisition_channel")
        .agg(
            customers_with_orders=("customer_id", "nunique"),
            total_orders=("order_id", "count"),
            total_revenue=("total_amount", "sum"),
        )
        .reset_index()
    )

    # All orders count (including cancelled/refunded)
    all_orders = (
        merged.groupby("acquisition_channel")["order_id"]
        .count()
        .reset_index(name="all_orders_count")
    )

    funnel = channel_customers.merge(channel_orders, on="acquisition_channel", how="left")
    funnel = funnel.merge(all_orders, on="acquisition_channel", how="left")
    funnel = funnel.fillna(0)

    funnel["conversion_rate"] = (
        funnel["customers_with_orders"] / funnel["total_customers"]
    ).round(4)
    funnel["avg_order_value"] = (
        funnel["total_revenue"] / funnel["total_orders"].replace(0, 1)
    ).round(2)
    funnel["total_revenue"] = funnel["total_revenue"].round(2)

    return funnel[
        ["acquisition_channel", "total_customers", "customers_with_orders",
         "total_orders", "total_revenue", "conversion_rate", "avg_order_value"]
    ].sort_values("total_revenue", ascending=False)


def plot_funnel(funnel_df: pd.DataFrame) -> go.Figure:
    """
    Create a funnel chart showing conversion by acquisition channel.

    Parameters
    ----------
    funnel_df : pd.DataFrame
        Output of conversion_by_channel().

    Returns
    -------
    plotly.graph_objects.Figure
    """
    df = funnel_df.sort_values("total_customers", ascending=False)

    fig = go.Figure(
        go.Funnel(
            y=df["acquisition_channel"],
            x=df["total_customers"],
            textinfo="value+percent previous",
            marker=dict(
                color=[
                    "#636EFA", "#EF553B", "#00CC96",
                    "#AB63FA", "#FFA15A", "#19D3F3",
                ][:len(df)]
            ),
        )
    )

    fig.update_layout(
        title="Customer Acquisition Funnel by Channel",
        font=dict(size=14),
        height=450,
    )
    return fig
