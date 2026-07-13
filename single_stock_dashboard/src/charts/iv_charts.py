"""ATM implied-volatility term-structure chart for comparables."""
from __future__ import annotations

from typing import Dict, Optional

import pandas as pd
import plotly.graph_objects as go

from src.charts._style import INK, SERIES, annotate_unavailable, apply_layout

# Fixed slot order for up to 6 lines (target + 5 comps), never cycled.
_SLOT_ORDER = [1, 2, 3, 5, 6, 4]


def make_iv_term_structure_chart(
    term_structures: Dict[str, pd.DataFrame],
    target_ticker: Optional[str] = None,
    height: int = 400,
) -> go.Figure:
    """One line per ticker: ATM implied vol vs days to expiry.

    The target ticker (when it has listed options) is drawn thicker; comps
    without usable option data are listed in an annotation rather than
    plotted as empty traces.
    """
    fig = go.Figure()
    title = "Comparables: ATM implied-vol term structure"
    subtitle = ("Median near-the-money IV per expiry, Yahoo option chains "
                "(retail-grade quotes — level check only)")

    plotted, missing = 0, []
    for name, ts in term_structures.items():
        if ts is None or ts.empty:
            missing.append(name)
            continue
        is_target = target_ticker is not None and name == target_ticker
        color = SERIES[_SLOT_ORDER[plotted % len(_SLOT_ORDER)]]
        fig.add_trace(go.Scatter(
            x=ts["days"], y=ts["atm_iv"] * 100, mode="lines+markers",
            name=f"{name} (target)" if is_target else name,
            line=dict(color=color, width=3 if is_target else 2),
            marker=dict(size=7),
            hovertemplate=f"{name} · %{{x}}d: %{{y:.1f}}%<extra></extra>",
        ))
        plotted += 1

    apply_layout(fig, title, subtitle, height=height)
    fig.update_xaxes(title_text="Days to expiry")
    fig.update_yaxes(title_text="ATM implied vol (%)", ticksuffix="%", rangemode="tozero")
    if plotted == 0:
        return annotate_unavailable(fig, "No usable option-chain data for any comparable")
    if missing:
        fig.add_annotation(
            text=f"No option data: {', '.join(missing)}",
            xref="paper", yref="paper", x=0.99, y=1.02, showarrow=False,
            font=dict(size=11, color=INK["muted"]), xanchor="right", yanchor="bottom",
        )
    return fig
