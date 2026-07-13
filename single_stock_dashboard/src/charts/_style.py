"""Shared Plotly styling so every ticker renders with one fixed template.

Palette: the validated reference categorical palette (slots used in their
fixed, CVD-safe order — never cycled or reordered). Status colors are the
reserved status palette and are never used for data series.
"""
from __future__ import annotations

import plotly.graph_objects as go

# Categorical slots, fixed order (light-surface steps).
SERIES = {
    1: "#2a78d6",  # blue
    2: "#1baf7a",  # aqua
    3: "#eda100",  # yellow
    4: "#008300",  # green
    5: "#4a3aa7",  # violet
    6: "#e34948",  # red
}

# Chart chrome and ink.
INK = {
    "primary": "#0b0b0b",
    "secondary": "#52514e",
    "muted": "#898781",
    "grid": "#e1e0d9",
    "baseline": "#c3c2b7",
    "surface": "#ffffff",
}

# Reserved status palette (data-quality flags only, never series colors).
STATUS = {
    "green": "#0ca30c",
    "amber": "#fab219",
    "red": "#d03b3b",
    "unavailable": "#898781",
}

COLORS = {
    "primary": SERIES[1],
    "secondary": SERIES[2],
    "tertiary": SERIES[3],
    "negative": SERIES[6],
    "violet": SERIES[5],
    "neutral": INK["muted"],
    "fill": "rgba(42, 120, 214, 0.50)",   # series-1 blue at fill opacity
    # Same-hue sequential steps for stacked components of one side.
    "blue_light": "#86b6ef",
    "orange": "#eb6834",
    "orange_light": "#f4a983",
}

FONT_FAMILY = 'system-ui, -apple-system, "Segoe UI", sans-serif'

LAYOUT_DEFAULTS = dict(
    template="plotly_white",
    paper_bgcolor=INK["surface"],
    plot_bgcolor=INK["surface"],
    font=dict(family=FONT_FAMILY, size=12, color=INK["secondary"]),
    hoverlabel=dict(font=dict(family=FONT_FAMILY, size=12)),
)

AXIS_DEFAULTS = dict(
    showline=False,
    zeroline=False,
    ticks="outside",
    ticklen=4,
    tickcolor="rgba(0,0,0,0)",
    tickfont=dict(size=11, color=INK["muted"]),
    title_font=dict(size=11, color=INK["muted"]),
)


def apply_layout(
    fig: go.Figure,
    title: str,
    subtitle: str = "",
    height: int = 380,
    legend: str = "top",
    legend_rows: int = 1,
) -> go.Figure:
    """One fixed template: quiet chrome, horizontal-only hairline grid.

    The title is pinned to the container top and the legend gets its own
    reserved band (``legend="top"`` above the plot, ``"bottom"`` below it)
    so the two can never collide. ``legend_rows`` reserves extra top margin
    for legends that wrap (e.g. 4-5 entries in a half-width chart).
    """
    text = (f'<span style="color:{INK["primary"]}"><b>{title}</b></span>'
            + (f'<br><sup style="color:{INK["secondary"]}">{subtitle}</sup>' if subtitle else ""))
    title_zone = 58 if subtitle else 44
    if legend == "top":
        legend_cfg = dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0,
                          font=dict(size=11, color=INK["secondary"]))
        top, bottom = title_zone + 26 * legend_rows, 44
    elif legend == "bottom":
        legend_cfg = dict(orientation="h", yanchor="top", y=-0.12, xanchor="left", x=0,
                          font=dict(size=11, color=INK["secondary"]))
        top, bottom = title_zone, 40 + 26 * legend_rows
    else:  # no legend
        legend_cfg = None
        fig.update_layout(showlegend=False)
        top, bottom = title_zone, 44
    fig.update_layout(
        title=dict(text=text, font=dict(size=15), x=0, xanchor="left",
                   xref="container", yref="container", y=0.985, yanchor="top",
                   pad=dict(l=8)),
        height=height,
        margin=dict(l=56, r=16, t=top, b=bottom),
        **LAYOUT_DEFAULTS,
    )
    if legend_cfg:
        fig.update_layout(legend=legend_cfg)
    fig.update_xaxes(showgrid=False, **AXIS_DEFAULTS)
    fig.update_yaxes(showgrid=True, gridcolor=INK["grid"], gridwidth=1, **AXIS_DEFAULTS)
    return fig


def annotate_unavailable(fig: go.Figure, message: str) -> go.Figure:
    fig.add_annotation(
        text=message, xref="paper", yref="paper", x=0.5, y=0.5,
        showarrow=False, font=dict(size=13, color=INK["muted"]),
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig
