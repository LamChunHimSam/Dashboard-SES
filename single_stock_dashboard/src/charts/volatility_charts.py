"""Yang-Zhang and realized-volatility spread charts."""
from __future__ import annotations

from typing import Optional

import pandas as pd
import plotly.graph_objects as go

from src.charts._style import COLORS, INK, SERIES, annotate_unavailable, apply_layout

# Fixed slot order: shortest window first (identity, never cycled).
YZ_SERIES = [
    ("yz_21d", "21d YZ", SERIES[1]),
    ("yz_63d", "63d YZ", SERIES[2]),
    ("yz_252d", "252d YZ", SERIES[3]),
]


def _clip_years(data, years: Optional[int]):
    """Restrict a series/frame to the trailing N years for display only."""
    if years is None or data is None or len(data) == 0:
        return data
    return data[data.index >= data.index.max() - pd.DateOffset(years=years)]


def make_yang_zhang_chart(data: pd.DataFrame, height: int = 420,
                          display_years: Optional[int] = 5) -> go.Figure:
    """Combined 21d/63d/252d rolling Yang-Zhang chart (one line per window)."""
    data = _clip_years(data, display_years)
    fig = go.Figure()
    missing = []
    for col, label, color in YZ_SERIES:
        if col in data.columns and data[col].notna().any():
            fig.add_trace(go.Scatter(
                x=data.index, y=data[col] * 100, mode="lines",
                name=label, line=dict(color=color, width=2),
                hovertemplate=f"{label}: %{{y:.1f}}%<extra></extra>",
            ))
        else:
            missing.append(label)

    subtitle = "Annualized OHLC estimator"
    if display_years:
        subtitle += f" · last {display_years}y"
    apply_layout(fig, "Rolling Yang–Zhang volatility", subtitle, height=height)
    fig.update_yaxes(title_text="Annualized volatility (%)", ticksuffix="%", rangemode="tozero")
    fig.update_layout(hovermode="x unified")
    if len(missing) == len(YZ_SERIES):
        return annotate_unavailable(fig, "Yang–Zhang volatility unavailable")
    if missing:
        fig.add_annotation(
            text=f"Unavailable: {', '.join(missing)} (insufficient history)",
            xref="paper", yref="paper", x=0.99, y=1.02, showarrow=False,
            font=dict(size=11, color=INK["muted"]), xanchor="right", yanchor="bottom",
        )
    return fig


def make_rv_spread_chart(
    spread: pd.Series,
    stock_rv: Optional[pd.Series] = None,
    index_rv: Optional[pd.Series] = None,
    benchmark_name: str = "benchmark",
    show_components: bool = False,
    height: int = 360,
    display_years: Optional[int] = 5,
) -> go.Figure:
    """30d RV spread chart; stock/index RV lines optional to avoid clutter."""
    fig = go.Figure()
    title = "30d realized-volatility spread"
    subtitle = f"Annualized, stock − {benchmark_name}"
    if display_years:
        subtitle += f" · last {display_years}y"
    if spread is None or spread.dropna().empty:
        apply_layout(fig, title, subtitle, height=height)
        return annotate_unavailable(fig, "Realized-volatility spread unavailable")
    spread = _clip_years(spread, display_years)
    stock_rv = _clip_years(stock_rv, display_years) if stock_rv is not None else None
    index_rv = _clip_years(index_rv, display_years) if index_rv is not None else None

    fig.add_trace(go.Scatter(
        x=spread.index, y=spread * 100, mode="lines", name="RV spread (stock − index)",
        line=dict(color=SERIES[1], width=2),
        hovertemplate="Spread: %{y:.1f}%<extra></extra>",
    ))

    if show_components:
        if stock_rv is not None:
            fig.add_trace(go.Scatter(x=stock_rv.index, y=stock_rv * 100, mode="lines",
                                     name="Stock 30d RV", line=dict(color=SERIES[2], width=1.5),
                                     hovertemplate="Stock RV: %{y:.1f}%<extra></extra>"))
        if index_rv is not None:
            fig.add_trace(go.Scatter(x=index_rv.index, y=index_rv * 100, mode="lines",
                                     name=f"{benchmark_name} 30d RV",
                                     line=dict(color=SERIES[3], width=1.5),
                                     hovertemplate="Index RV: %{y:.1f}%<extra></extra>"))

    apply_layout(fig, title, subtitle, height=height)
    fig.add_hline(y=0, line_color=INK["baseline"], line_width=1)
    fig.update_yaxes(title_text="Volatility spread (%)", ticksuffix="%")
    fig.update_layout(hovermode="x unified")
    return fig
