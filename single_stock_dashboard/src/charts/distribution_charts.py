"""Return histograms with Student-t overlays (PRD 8.3)."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from src.charts._style import COLORS, INK, SERIES, annotate_unavailable, apply_layout
from src.validation.schemas import StudentTFit


def make_return_distribution_chart(
    returns: pd.Series,
    horizon: int,
    fit: StudentTFit,
    density_grid: pd.DataFrame,
    height: int = 320,
) -> go.Figure:
    """Histogram (density-normalized) of simple percentage returns + t overlay."""
    fig = go.Figure()
    title = f"{horizon}-day return distribution"
    clean = returns.dropna()
    if clean.empty:
        apply_layout(fig, title, "", height=height)
        return annotate_unavailable(fig, "No return observations available")

    # Percentages on the x-axis; density normalization keeps the fitted
    # curve comparable to the histogram (PRD 8.3).
    fig.add_trace(go.Histogram(
        x=clean * 100, histnorm="probability density",
        name="Observed", marker=dict(color=COLORS["fill"],
                                     line=dict(color=INK["surface"], width=1)),
        hovertemplate="Return %{x}: density %{y:.3f}<extra></extra>",
    ))
    if fit.success and not density_grid.empty:
        fig.add_trace(go.Scatter(
            x=density_grid["x"] * 100, y=density_grid["density"] / 100,
            mode="lines", name=f"Student-t (df={fit.df:.1f})",
            line=dict(color=SERIES[6], width=2), hoverinfo="skip",
        ))
        subtitle = f"n = {fit.n_obs:,} · overlapping"
    else:
        subtitle = f"n = {len(clean):,} · no t-fit ({fit.message})"

    apply_layout(fig, title, subtitle, height=height)
    fig.add_vline(x=0, line_color=INK["baseline"], line_width=1)
    fig.update_xaxes(title_text="Return (%)", ticksuffix="%")
    fig.update_yaxes(title_text="Density")
    fig.update_layout(bargap=0.02)
    return fig
