"""
E-Commerce Analytics Dashboard.

Plotly Dash application with 4 tabs:
1. Overview KPIs
2. RFM Segmentation
3. Cohort Retention
4. Store Comparison

Styled with Infinity Bootstrap dark theme palette.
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
# Design Tokens — Infinity Bootstrap inspired palette
# ---------------------------------------------------------------------------
COLORS = {
    "bg_dark": "#191c2d",
    "bg_card": "#252f37",
    "bg_surface": "#1e2438",
    "text_primary": "#ffffff",
    "text_secondary": "#939FA7",
    "accent": "#5e72e4",
    "accent_hover": "#7c8cf8",
    "success": "#2dce89",
    "warning": "#fb6340",
    "info": "#11cdef",
    "danger": "#f5365c",
    "border": "rgba(255, 255, 255, 0.1)",
}

FONT_FAMILY = "'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"

PLOTLY_TEMPLATE = {
    "layout": {
        "paper_bgcolor": COLORS["bg_surface"],
        "plot_bgcolor": COLORS["bg_surface"],
        "font": {"color": COLORS["text_secondary"], "family": FONT_FAMILY, "size": 13},
        "title": {"font": {"color": COLORS["text_primary"], "size": 16}},
        "xaxis": {
            "gridcolor": COLORS["border"],
            "linecolor": COLORS["border"],
            "zerolinecolor": COLORS["border"],
        },
        "yaxis": {
            "gridcolor": COLORS["border"],
            "linecolor": COLORS["border"],
            "zerolinecolor": COLORS["border"],
        },
        "margin": {"l": 50, "r": 30, "t": 50, "b": 50},
    }
}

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
# KPI Calculations
# ---------------------------------------------------------------------------
total_revenue = completed_orders["total_amount"].sum()
total_orders = len(completed_orders)
total_customers = completed_orders["customer_id"].nunique()
avg_order_value = total_revenue / total_orders if total_orders > 0 else 0

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
KPI_STYLE = {
    "textAlign": "center",
    "padding": "24px 16px",
    "backgroundColor": COLORS["bg_card"],
    "borderRadius": "12px",
    "border": f"1px solid {COLORS['border']}",
    "margin": "8px",
    "flex": "1",
    "minWidth": "180px",
    "boxShadow": "0 4px 16px rgba(0, 0, 0, 0.3)",
}

KPI_VALUE_STYLE = {
    "color": COLORS["text_primary"],
    "fontSize": "28px",
    "fontWeight": "700",
    "margin": "0 0 4px 0",
}

KPI_LABEL_STYLE = {
    "color": COLORS["text_secondary"],
    "fontSize": "13px",
    "margin": "0",
    "textTransform": "uppercase",
    "letterSpacing": "1px",
}

TAB_STYLE = {
    "backgroundColor": COLORS["bg_dark"],
    "color": COLORS["text_secondary"],
    "border": f"1px solid {COLORS['border']}",
    "borderRadius": "8px 8px 0 0",
    "padding": "12px 20px",
    "fontFamily": FONT_FAMILY,
    "fontSize": "14px",
    "fontWeight": "500",
}

TAB_SELECTED_STYLE = {
    **TAB_STYLE,
    "backgroundColor": COLORS["bg_card"],
    "color": COLORS["text_primary"],
    "borderBottom": f"2px solid {COLORS['accent']}",
}

# ---------------------------------------------------------------------------
# App Layout
# ---------------------------------------------------------------------------
app = Dash(__name__)
app.title = "E-Commerce Analytics | Laura Prieto"

app.layout = html.Div(
    style={
        "fontFamily": FONT_FAMILY,
        "backgroundColor": COLORS["bg_dark"],
        "minHeight": "100vh",
        "padding": "0",
        "margin": "0",
    },
    children=[
        # Header
        html.Div(
            style={
                "background": f"linear-gradient(135deg, {COLORS['bg_dark']} 0%, {COLORS['bg_surface']} 100%)",
                "padding": "32px 40px 20px",
                "borderBottom": f"1px solid {COLORS['border']}",
            },
            children=[
                html.Div(
                    style={"display": "flex", "justifyContent": "space-between", "alignItems": "center"},
                    children=[
                        html.Div([
                            html.H1(
                                "E-Commerce Analytics",
                                style={
                                    "color": COLORS["text_primary"],
                                    "fontSize": "28px",
                                    "fontWeight": "700",
                                    "margin": "0",
                                },
                            ),
                            html.P(
                                "420 stores | Shopify & WooCommerce | LATAM",
                                style={
                                    "color": COLORS["text_secondary"],
                                    "fontSize": "14px",
                                    "margin": "4px 0 0",
                                },
                            ),
                        ]),
                        html.Div(
                            style={
                                "backgroundColor": COLORS["accent"],
                                "color": "#fff",
                                "padding": "8px 16px",
                                "borderRadius": "8px",
                                "fontSize": "12px",
                                "fontWeight": "600",
                                "letterSpacing": "1px",
                            },
                            children="LAURA PRIETO",
                        ),
                    ],
                ),
            ],
        ),
        # Tabs
        html.Div(
            style={"padding": "0 40px"},
            children=[
                dcc.Tabs(
                    id="tabs",
                    value="tab-overview",
                    children=[
                        dcc.Tab(label="Overview", value="tab-overview",
                                style=TAB_STYLE, selected_style=TAB_SELECTED_STYLE),
                        dcc.Tab(label="RFM Segmentation", value="tab-rfm",
                                style=TAB_STYLE, selected_style=TAB_SELECTED_STYLE),
                        dcc.Tab(label="Cohort Retention", value="tab-cohort",
                                style=TAB_STYLE, selected_style=TAB_SELECTED_STYLE),
                        dcc.Tab(label="Store Performance", value="tab-stores",
                                style=TAB_STYLE, selected_style=TAB_SELECTED_STYLE),
                    ],
                    style={"marginTop": "16px"},
                ),
                html.Div(id="tab-content", style={"padding": "24px 0"}),
            ],
        ),
        # Footer
        html.Div(
            style={
                "textAlign": "center",
                "padding": "20px 40px",
                "borderTop": f"1px solid {COLORS['border']}",
                "color": COLORS["text_secondary"],
                "fontSize": "12px",
            },
            children="Portfolio | github.com/Teodora777",
        ),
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


def _apply_theme(fig):
    """Apply Infinity dark theme to a plotly figure."""
    fig.update_layout(
        paper_bgcolor=COLORS["bg_surface"],
        plot_bgcolor=COLORS["bg_surface"],
        font=dict(color=COLORS["text_secondary"], family=FONT_FAMILY, size=13),
        title_font=dict(color=COLORS["text_primary"], size=16),
        xaxis=dict(gridcolor=COLORS["border"], linecolor=COLORS["border"],
                   zerolinecolor=COLORS["border"]),
        yaxis=dict(gridcolor=COLORS["border"], linecolor=COLORS["border"],
                   zerolinecolor=COLORS["border"]),
        margin=dict(l=50, r=30, t=50, b=50),
        legend=dict(font=dict(color=COLORS["text_secondary"])),
    )
    return fig


def _card(children, **style_overrides):
    """Wrap content in a dark card container."""
    base = {
        "backgroundColor": COLORS["bg_card"],
        "borderRadius": "12px",
        "border": f"1px solid {COLORS['border']}",
        "padding": "16px",
        "margin": "8px",
        "boxShadow": "0 4px 16px rgba(0, 0, 0, 0.3)",
    }
    base.update(style_overrides)
    return html.Div(style=base, children=children)


def _render_overview():
    """Tab 1: Overview KPIs with summary charts."""
    rev = completed_orders.copy()
    rev["order_date"] = pd.to_datetime(rev["order_date"])
    monthly_rev = (
        rev.groupby(rev["order_date"].dt.to_period("M"))["total_amount"]
        .sum()
        .reset_index()
    )
    monthly_rev["order_date"] = monthly_rev["order_date"].astype(str)

    fig_revenue = px.area(
        monthly_rev, x="order_date", y="total_amount",
        title="Monthly Revenue Trend",
        labels={"order_date": "Month", "total_amount": "Revenue ($)"},
        color_discrete_sequence=[COLORS["accent"]],
    )
    fig_revenue.update_traces(
        fill="tozeroy",
        fillcolor=f"rgba(94, 114, 228, 0.15)",
        line=dict(width=2),
    )
    _apply_theme(fig_revenue)

    status_counts = orders["order_status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]
    fig_status = px.pie(
        status_counts, names="status", values="count",
        title="Orders by Status",
        color_discrete_sequence=[COLORS["success"], COLORS["warning"], COLORS["danger"]],
        hole=0.45,
    )
    _apply_theme(fig_status)

    kpi_data = [
        (f"${total_revenue:,.0f}", "Total Revenue", COLORS["accent"]),
        (f"{total_orders:,}", "Completed Orders", COLORS["success"]),
        (f"{total_customers:,}", "Active Customers", COLORS["info"]),
        (f"${avg_order_value:,.2f}", "Avg Order Value", COLORS["warning"]),
    ]

    return html.Div([
        html.Div(
            style={"display": "flex", "justifyContent": "space-around", "flexWrap": "wrap"},
            children=[
                html.Div(style=KPI_STYLE, children=[
                    html.H3(value, style={**KPI_VALUE_STYLE, "color": color}),
                    html.P(label, style=KPI_LABEL_STYLE),
                ])
                for value, label, color in kpi_data
            ],
        ),
        html.Div(
            style={"display": "flex", "flexWrap": "wrap", "marginTop": "16px"},
            children=[
                _card([dcc.Graph(figure=fig_revenue)], flex="2"),
                _card([dcc.Graph(figure=fig_status)], flex="1"),
            ],
        ),
    ])


def _render_rfm():
    """Tab 2: RFM Segmentation."""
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
        segment_summary, path=["segment"], values="count",
        color="avg_monetary", color_continuous_scale="Tealgrn",
        title="Customer Segments by Count (color = avg monetary value)",
        hover_data={"avg_recency": True, "avg_monetary": True},
    )
    fig_treemap.update_layout(height=500)
    _apply_theme(fig_treemap)

    fig_bar = px.bar(
        segment_summary.sort_values("count", ascending=True),
        x="count", y="segment", orientation="h",
        title="Customers per Segment",
        color="avg_monetary", color_continuous_scale="Tealgrn",
    )
    _apply_theme(fig_bar)

    return html.Div([
        _card([dcc.Graph(figure=fig_treemap)]),
        _card([dcc.Graph(figure=fig_bar)]),
    ])


def _render_cohort():
    """Tab 3: Cohort Retention heatmap."""
    ret_display = retention.iloc[:, :13].tail(18)

    fig = go.Figure(
        data=go.Heatmap(
            z=ret_display.values,
            x=[f"Month {i}" for i in ret_display.columns],
            y=ret_display.index.tolist(),
            colorscale=[
                [0, COLORS["bg_dark"]],
                [0.5, COLORS["accent"]],
                [1, COLORS["success"]],
            ],
            text=[[f"{v:.0%}" for v in row] for row in ret_display.values],
            texttemplate="%{text}",
            textfont={"size": 11, "color": "#ffffff"},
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
    _apply_theme(fig)

    return _card([dcc.Graph(figure=fig)])


def _render_stores():
    """Tab 4: Store Comparison charts."""
    store_revenue = (
        completed_orders.groupby("store_id")["total_amount"]
        .sum()
        .reset_index()
        .merge(stores[["store_id", "store_name", "platform", "category", "country"]], on="store_id")
        .sort_values("total_amount", ascending=False)
        .head(20)
    )

    fig_top = px.bar(
        store_revenue, x="store_name", y="total_amount", color="platform",
        title="Top 20 Stores by Revenue",
        labels={"total_amount": "Revenue ($)", "store_name": "Store"},
        color_discrete_map={"Shopify": COLORS["accent"], "WooCommerce": COLORS["success"]},
    )
    fig_top.update_layout(xaxis_tickangle=-45, height=450)
    _apply_theme(fig_top)

    country_revenue = (
        completed_orders.merge(stores[["store_id", "country"]], on="store_id")
        .groupby("country")["total_amount"]
        .sum()
        .reset_index()
        .sort_values("total_amount", ascending=False)
    )

    fig_country = px.bar(
        country_revenue, x="country", y="total_amount",
        title="Revenue by Country",
        labels={"total_amount": "Revenue ($)"},
        color="total_amount", color_continuous_scale="Blues",
    )
    _apply_theme(fig_country)

    category_revenue = (
        completed_orders.merge(stores[["store_id", "category"]], on="store_id")
        .groupby("category")["total_amount"]
        .sum()
        .reset_index()
        .sort_values("total_amount", ascending=False)
    )

    fig_category = px.bar(
        category_revenue, x="category", y="total_amount",
        title="Revenue by Category",
        labels={"total_amount": "Revenue ($)"},
        color="total_amount", color_continuous_scale="Tealgrn",
    )
    _apply_theme(fig_category)

    return html.Div([
        _card([dcc.Graph(figure=fig_top)]),
        html.Div(
            style={"display": "flex", "flexWrap": "wrap"},
            children=[
                _card([dcc.Graph(figure=fig_country)], flex="1"),
                _card([dcc.Graph(figure=fig_category)], flex="1"),
            ],
        ),
    ])


if __name__ == "__main__":
    app.run(debug=True, port=8050)
