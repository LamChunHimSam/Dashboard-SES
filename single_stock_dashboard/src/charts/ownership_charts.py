"""Ownership-structure donut chart."""
from __future__ import annotations

import plotly.graph_objects as go

from src.charts._style import INK, SERIES, annotate_unavailable, apply_layout


def make_ownership_chart(holders: dict, height: int = 320) -> go.Figure:
    """Institutional / insider / retail-or-other split as a donut.

    Slices are omitted (not zeroed) where the underlying percentage is
    unavailable.
    """
    fig = go.Figure()
    slices = [
        ("Institutional", holders.get("institution_pct"), SERIES[1]),
        ("Insider", holders.get("insider_pct"), SERIES[2]),
        ("Retail / other", holders.get("retail_pct"), SERIES[3]),
    ]
    labels = [name for name, v, _ in slices if v is not None]
    values = [v for _, v, _ in slices if v is not None]
    colors = [c for _, v, c in slices if v is not None]

    if not values:
        apply_layout(fig, "Ownership structure", "", height=height, legend=None)
        return annotate_unavailable(fig, "Ownership data unavailable")

    fig.add_trace(go.Pie(
        labels=labels, values=values, hole=0.55, sort=False,
        marker=dict(colors=colors, line=dict(color=INK["surface"], width=2)),
        textinfo="label+percent", textposition="outside",
        textfont=dict(size=11, color=INK["secondary"]),
        hovertemplate="%{label}: %{percent}<extra></extra>",
    ))
    apply_layout(fig, "Ownership structure",
                 "Share of stock held, per Yahoo Finance", height=height, legend=None)
    return fig
