"""Historical price chart."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from src.charts._style import SERIES, apply_layout


def make_price_chart(prices: pd.DataFrame, ticker: str, currency: str = "",
                     height: int = 360) -> go.Figure:
    """Adjusted close price history line chart."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=prices.index, y=prices["Close"], mode="lines",
        name="Close (adjusted)", line=dict(color=SERIES[1], width=2),
        hovertemplate="%{y:,.2f}<extra></extra>",
    ))
    unit = f" ({currency})" if currency else ""
    apply_layout(fig, f"{ticker} price history",
                 "Corporate-action adjusted daily close", height=height)
    fig.update_yaxes(title_text=f"Price{unit}")
    fig.update_layout(hovermode="x unified", showlegend=False)
    return fig
