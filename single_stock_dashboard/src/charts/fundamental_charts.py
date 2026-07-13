"""Income-statement and balance-sheet charts (PRD 9.3, 9.4)."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.charts._style import COLORS, INK, SERIES, STATUS, annotate_unavailable, apply_layout


def make_income_statement_chart(income_view: dict, currency: str = "", height: int = 400) -> go.Figure:
    """Clustered bars (revenue / operating metric / net income) + margin line.

    Missing operating-profit values are passed through as NaN so Plotly
    leaves a gap instead of drawing a zero bar. The secondary margin axis is
    an explicit PRD requirement (9.3).
    """
    view: pd.DataFrame = income_view.get("view", pd.DataFrame())
    labels = income_view.get("labels", [])
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    if view.empty:
        apply_layout(fig, "Financial performance", "", height=height)
        return annotate_unavailable(fig, "Income-statement data unavailable")

    operating = income_view["operating_metric"]
    frequency = income_view.get("frequency", "quarterly")

    # Bar order per period: revenue (left), operating metric (middle), net income (right).
    fig.add_trace(go.Bar(x=labels, y=view["revenue"], name="Revenue",
                         marker=dict(color=SERIES[1]),
                         hovertemplate="Revenue: %{y:,.0f}<extra></extra>"),
                  secondary_y=False)
    if operating.available:
        fig.add_trace(go.Bar(x=labels, y=view["operating"], name=operating.display_name,
                             marker=dict(color=SERIES[2]),
                             hovertemplate=f"{operating.display_name}: %{{y:,.0f}}<extra></extra>"),
                      secondary_y=False)
    fig.add_trace(go.Bar(x=labels, y=view["net_income"], name="Net Income",
                         marker=dict(color=SERIES[3]),
                         hovertemplate="Net income: %{y:,.0f}<extra></extra>"),
                  secondary_y=False)
    fig.add_trace(go.Scatter(x=labels, y=view["margin"] * 100, name="Net income margin",
                             mode="lines+markers",
                             line=dict(color=SERIES[5], width=2),
                             marker=dict(size=8),
                             hovertemplate="Margin: %{y:.1f}%<extra></extra>"),
                  secondary_y=True)

    subtitle = f"{frequency.capitalize()} data"
    if operating.available:
        subtitle += f" · operating metric: {operating.display_name}"
    subtitle += " · margin on right axis"
    apply_layout(fig, "Financial performance", subtitle, height=height,
                 legend="bottom", legend_rows=1)
    unit = f" ({currency})" if currency else ""
    fig.update_yaxes(title_text=f"Amount{unit}", tickformat="~s", secondary_y=False)
    fig.update_yaxes(title_text="Net income margin (%)", ticksuffix="%",
                     showgrid=False, secondary_y=True)
    fig.update_layout(barmode="group", bargap=0.25, bargroupgap=0.08)
    if (view["net_income"].dropna() < 0).any() or (view["margin"].dropna() < 0).any():
        fig.add_hline(y=0, line_color=INK["baseline"], line_width=1, secondary_y=False)
    return fig


def make_balance_sheet_chart(snapshot, height: int = 400) -> go.Figure:
    """Two stacked bars: assets vs liabilities + equity, with reconciliation.

    Same-side components share one hue in sequential steps (assets = blues,
    liabilities = oranges); equity gets its own categorical hue.
    """
    fig = go.Figure()
    if snapshot is None or snapshot.period is None:
        apply_layout(fig, "Balance-sheet reconciliation", "", height=height)
        return annotate_unavailable(fig, "Balance-sheet data unavailable")

    assets_x, financing_x = "Assets", "Liabilities + Equity"
    surface_gap = dict(line=dict(color=INK["surface"], width=2))
    components = [
        (assets_x, snapshot.current_assets, "Current assets", SERIES[1]),
        (assets_x, snapshot.non_current_assets, "Non-current assets", COLORS["blue_light"]),
        (financing_x, snapshot.current_liabilities, "Current liabilities", COLORS["orange"]),
        (financing_x, snapshot.non_current_liabilities, "Non-current liabilities", COLORS["orange_light"]),
        (financing_x, snapshot.equity, "Total equity", SERIES[2]),
    ]
    for x, value, name, color in components:
        if value is not None:
            fig.add_trace(go.Bar(
                x=[x], y=[value], name=name,
                marker=dict(color=color, **surface_gap),
                hovertemplate=f"{name}: %{{y:,.0f}}<extra></extra>",
            ))

    date_str = snapshot.period.strftime("%d %b %Y")
    if snapshot.mismatch_pct is not None:
        recon = f"Mismatch: {snapshot.difference:,.0f} ({snapshot.mismatch_pct:.2%})"
    else:
        recon = "Reconciliation unavailable (incomplete components)"
    subtitle = (f"As of {date_str} · {snapshot.frequency} · "
                f"{snapshot.currency or 'currency N/A'} · {recon}")
    apply_layout(fig, "Balance-sheet reconciliation", subtitle, height=height,
                 legend="bottom", legend_rows=2)
    fig.update_yaxes(title_text=f"Amount ({snapshot.currency or 'N/A'})", tickformat="~s")
    fig.update_layout(barmode="stack", bargap=0.45)
    # Status flag: icon + label, never color alone. Sits inside the plot
    # area top-right, clear of the title/subtitle band.
    icon = {"green": "✓", "amber": "⚠", "red": "✕"}.get(snapshot.status, "–")
    fig.add_annotation(
        text=f"<b>{icon} {snapshot.status.upper()}</b>", xref="paper", yref="paper",
        x=0.99, y=0.98, showarrow=False, xanchor="right", yanchor="top",
        font=dict(size=12, color=STATUS.get(snapshot.status, INK["muted"])),
    )
    return fig
