"""
E-Commerce Analytics Dashboard.

Plotly Dash application with 4 tabs:
1. Overview KPIs
2. RFM Segmentation
3. Cohort Retention
4. Store Comparison

Run with: python dashboard/app.py
Dashboard available at http://localhost:8050
"""

import os
import sys

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output

# Add project root to path for imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.rfm import RFMAnalyzer
from src.cohort import CohortAnalyzer
from src.clv import compute_clv_simple, segment_by_clv

# ---------------------------------------------------------------------------
# Data Loading
# ---------------------------------------------------------------------------
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

stores = pd.read_csv(os.path.join(DATA_DIR, "stores.csv"))
customers = pd.read_csv(os.path.join(DATA_DIR, "customers.csv"))
orders = pd.read_csv(os.path.join(DATA_DIR, "orders.csv"))

# Pre-compute analytics
rfm_analyzer = RFMAnalyzer()
rfm = rfm_analyzer.compute_rfm(orders)
rfm_scored = rfm_analyzer.score_rfm(rfm)
rfm_segmented = rfm_analyzer.segment_customers(rfm_scored)

cohort_analyzer = CohortAnalyzer()
cohort_matrix = cohort_analyzer.build_cohort_matrix(orders)
retention = cohort_analyzer.compute_retention(cohort_matrix)

completed_orders = orders[orders["order_status"] == "completed"]

# ---------------------------------------------------------------------------
# App Layout
# ---------------------------------------------------------------------------
app = Dash(__name__)
app.title = "E-Commerce Analytics Dashboard"

# KPI calculations
total_revenue = completed_orders["total_amount"].sum()
total_orders = len(completed_orders)
total_customers = completed_orders["customer_id"].nunique()
avg_order_value = total_revenue / total_orders if total_orders > 0 else 0

KPI_STYLE = {
    "textAlign": "center",
    "padding": "20px",
    "backgroundColor": "#f8f9fa",
    "borderRadius": "10px",
    "margin": "10px",
    "flex": "1",
}

app.layout = html.Div(
    style={"fontFamily": "Arial, sans-serif", "margin": "20px"},
    children=[
        html.H1(
            "E-Commerce Analytics Dashboard",
            style={"textAlign": "center", "color": "#2c3e50"},
        ),
        dcc.Tabs(
            id="tabs",
            value="tab-overview",
            children=[
                dcc.Tab(label="Overview KPIs", value="tab-overview"),
                dcc.Tab(label="RFM Segmentation", value="tab-rfm"),
                dcc.Tab(label="Cohort Retention", value="tab-cohort"),
                dcc.Tab(label="Store Comparison", value="tab-stores"),
            ],
        ),
        html.Div(id="tab-content", style={"padding": "20px"}),
    ],
)


# ---------------------------------------------------------------------------
# Callbacks
# ---------------------------------------------------------------------------
@app.callback(Output("tab-content", "children"), Input("tabs", "value"))
def render_tab(tab):
    if tab == "tab-overview":
        return _render_overview()
    elif tab == "tab-rfm":
        return _render_rfm()
    elif tab == "tab-cohort":
        return _render_cohort()
    elif tab == "tab-stores":
        return _render_stores()


def _render_overview():
    """Tab 1: Overview KPIs with summary charts."""
    # Monthly revenue trend
    rev = completed_orders.copy()
    rev["order_date"] = pd.to_datetime(rev["order_date"])
    monthly_rev = (
        rev.groupby(rev["order_date"].dt.to_period("M"))["total_amount"]
        .sum()
        .reset_index()
    )
    monthly_rev["order_date"] = monthly_rev["order_date"].astype(str)

    fig_revenue = px.line(
        monthly_rev,
        x="order_date",
        y="total_amount",
        title="Monthly Revenue Trend",
        labels={"order_date": "Month", "total_amount": "Revenue ($)"},
    )

    # Orders by status
    status_counts = orders["order_status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]
    fig_status = px.pie(
        status_counts,
        names="status",
        values="count",
        title="Orders by Status",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )

    return html.Div([
        html.Div(
            style={"display": "flex", "justifyContent": "space-around", "flexWrap": "wrap"},
            children=[
                html.Div(style=KPI_STYLE, children=[
                    html.H3(f"${total_revenue:,.0f}"),
                    html.P("Total Revenue"),
                ]),
                html.Div(style=KPI_STYLE, children=[
                    html.H3(f"{total_orders:,}"),
                    html.P("Completed Orders"),
                ]),
                html.Div(style=KPI_STYLE, children=[
                    html.H3(f"{total_customers:,}"),
                    html.P("Active Customers"),
                ]),
                html.Div(style=KPI_STYLE, children=[
                    html.H3(f"${avg_order_value:,.2f}"),
                    html.P("Avg Order Value"),
                ]),
            ],
        ),
        html.Div(
            style={"display": "flex", "flexWrap": "wrap"},
            children=[
                html.Div(style={"flex": "2"}, children=[dcc.Graph(figure=fig_revenue)]),
                html.Div(style={"flex": "1"}, children=[dcc.Graph(figure=fig_status)]),
            ],
        ),
    ])


def _render_rfm():
    """Tab 2: RFM Segmentation treemap."""
    segment_summary = (
        rfm_segmented.groupby("segment")
        .agg(
            count=("customer_id", "count"),
            avg_monetary=("monetary", "mean"),
            avg_recency=("recency", "mean"),
        )
        .reset_index()
    )
    segment_summary["avg_monetary"] = segment_summary["avg_monetary"].round(2)
    segment_summary["avg_recency"] = segment_summary["avg_recency"].round(0)

    fig_treemap = px.treemap(
        segment_summary,
        path=["segment"],
        values="count",
        color="avg_monetary",
        color_continuous_scale="RdYlGn",
        title="Customer Segments by Count (color = avg monetary value)",
        hover_data={"avg_recency": True, "avg_monetary": True},
    )
    fig_treemap.update_layout(height=550)

    # Segment distribution bar chart
    fig_bar = px.bar(
        segment_summary.sort_values("count", ascending=True),
        x="count",
        y="segment",
        orientation="h",
        title="Customers per Segment",
        color="avg_monetary",
        color_continuous_scale="Viridis",
    )

    return html.Div([
        dcc.Graph(figure=fig_treemap),
        dcc.Graph(figure=fig_bar),
    ])


def _render_cohort():
    """Tab 3: Cohort Retention heatmap."""
    # Limit to first 12 periods and recent cohorts for readability
    ret_display = retention.iloc[:, :13].tail(18)

    fig = go.Figure(
        data=go.Heatmap(
            z=ret_display.values,
            x=[f"Month {i}" for i in ret_display.columns],
            y=ret_display.index.tolist(),
            colorscale="YlOrRd",
            reversescale=True,
            text=[[f"{v:.0%}" for v in row] for row in ret_display.values],
            texttemplate="%{text}",
            hovertemplate="Cohort: %{y}<br>%{x}<br>Retention: %{text}<extra></extra>",
        )
    )
    fig.update_layout(
        title="Monthly Cohort Retention Rates",
        xaxis_title="Months Since First Purchase",
        yaxis_title="Cohort",
        height=600,
        yaxis=dict(autorange="reversed"),
    )

    return html.Div([dcc.Graph(figure=fig)])


def _render_stores():
    """Tab 4: Store Comparison charts."""
    # Revenue by store (top 20)
    store_revenue = (
        completed_orders.groupby("store_id")["total_amount"]
        .sum()
        .reset_index()
        .merge(stores[["store_id", "store_name", "platform", "category", "country"]], on="store_id")
        .sort_values("total_amount", ascending=False)
        .head(20)
    )

    fig_top = px.bar(
        store_revenue,
        x="store_name",
        y="total_amount",
        color="platform",
        title="Top 20 Stores by Revenue",
        labels={"total_amount": "Revenue ($)", "store_name": "Store"},
    )
    fig_top.update_layout(xaxis_tickangle=-45, height=450)

    # Revenue by country
    country_revenue = (
        completed_orders.merge(stores[["store_id", "country"]], on="store_id")
        .groupby("country")["total_amount"]
        .sum()
        .reset_index()
        .sort_values("total_amount", ascending=False)
    )

    fig_country = px.bar(
        country_revenue,
        x="country",
        y="total_amount",
        title="Revenue by Country",
        labels={"total_amount": "Revenue ($)"},
        color="total_amount",
        color_continuous_scale="Blues",
    )

    # Revenue by category
    category_revenue = (
        completed_orders.merge(stores[["store_id", "category"]], on="store_id")
        .groupby("category")["total_amount"]
        .sum()
        .reset_index()
        .sort_values("total_amount", ascending=False)
    )

    fig_category = px.bar(
        category_revenue,
        x="category",
        y="total_amount",
        title="Revenue by Category",
        labels={"total_amount": "Revenue ($)"},
        color="total_amount",
        color_continuous_scale="Greens",
    )

    return html.Div([
        dcc.Graph(figure=fig_top),
        html.Div(
            style={"display": "flex", "flexWrap": "wrap"},
            children=[
                html.Div(style={"flex": "1"}, children=[dcc.Graph(figure=fig_country)]),
                html.Div(style={"flex": "1"}, children=[dcc.Graph(figure=fig_category)]),
            ],
        ),
    ])


if __name__ == "__main__":
    app.run(debug=True, port=8050)
