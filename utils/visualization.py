"""Shared visualization theme and helpers for consistent styling across projects."""

import matplotlib.pyplot as plt
import matplotlib as mpl

PALETTE = {
    "primary": "#2E86AB",
    "secondary": "#A23B72",
    "success": "#2ECC71",
    "warning": "#F39C12",
    "danger": "#E74C3C",
    "info": "#3498DB",
    "dark": "#2C3E50",
    "light": "#ECF0F1",
}

COLORS_SEQUENTIAL = ["#2E86AB", "#A23B72", "#F18F01", "#2ECC71", "#E74C3C", "#9B59B6", "#1ABC9C"]


def set_portfolio_theme():
    """Apply consistent matplotlib styling across all portfolio projects."""
    plt.style.use("seaborn-v0_8-whitegrid")
    mpl.rcParams.update(
        {
            "figure.figsize": (10, 6),
            "figure.dpi": 100,
            "axes.titlesize": 14,
            "axes.labelsize": 12,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "legend.fontsize": 10,
            "font.family": "sans-serif",
            "axes.prop_cycle": mpl.cycler(color=COLORS_SEQUENTIAL),
        }
    )


def format_metric(value: float, metric_type: str = "percentage") -> str:
    """Format a metric value for display."""
    if metric_type == "percentage":
        return f"{value:.1%}"
    elif metric_type == "currency":
        return f"${value:,.2f}"
    elif metric_type == "integer":
        return f"{value:,.0f}"
    return f"{value:.4f}"
