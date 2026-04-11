"""Material selection and comparison utilities."""

import pandas as pd
import plotly.graph_objects as go
from .parametric_optimizer import MATERIALS_DB


def material_comparison_matrix(requirements: dict = None) -> pd.DataFrame:
    """Create a comparison matrix of all available materials."""
    rows = []
    for name, props in MATERIALS_DB.items():
        rows.append({"material": name, **props})
    df = pd.DataFrame(rows).set_index("material")
    return df


def ashby_plot(x_prop: str = "density", y_prop: str = "yield_strength",
               title: str = None) -> go.Figure:
    """Create an Ashby-style material selection plot."""
    df = material_comparison_matrix()

    fig = go.Figure()

    for material in df.index:
        fig.add_trace(go.Scatter(
            x=[df.loc[material, x_prop]],
            y=[df.loc[material, y_prop]],
            mode="markers+text",
            name=material,
            text=[material],
            textposition="top center",
            marker=dict(size=15),
        ))

    fig.update_layout(
        title=title or f"Ashby Plot: {y_prop} vs {x_prop}",
        xaxis_title=x_prop.replace("_", " ").title(),
        yaxis_title=y_prop.replace("_", " ").title(),
        showlegend=False,
        template="plotly_white",
        width=700,
        height=500,
    )

    return fig
