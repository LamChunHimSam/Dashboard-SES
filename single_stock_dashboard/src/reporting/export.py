"""Report generation: standalone HTML, processed-data CSV, chart PNGs (PRD 15)."""
from __future__ import annotations

import datetime as dt
import io
import zipfile
from pathlib import Path
from typing import Dict, Optional

import pandas as pd
import plotly.graph_objects as go

from src.reporting.formatting import fmt_compact, fmt_date, fmt_price, fmt_ratio, fmt_vol

_REPORT_CSS = """
body { font-family: 'Segoe UI', Arial, sans-serif; margin: 24px auto; max-width: 1200px; color: #222; }
h1 { font-size: 22px; margin-bottom: 2px; }
.sub { color: #666; font-size: 13px; margin-bottom: 18px; }
.cards { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 18px; }
.card { border: 1px solid #ddd; border-radius: 6px; padding: 10px 16px; min-width: 130px; }
.card .label { font-size: 11px; color: #777; text-transform: uppercase; }
.card .value { font-size: 17px; font-weight: 600; }
.chart { margin-bottom: 24px; }
table { border-collapse: collapse; font-size: 13px; margin-bottom: 18px; }
th, td { border: 1px solid #ddd; padding: 5px 10px; text-align: right; }
th:first-child, td:first-child { text-align: left; }
.warnings { background: #fff8e1; border: 1px solid #e6c200; border-radius: 6px; padding: 10px 16px; font-size: 13px; }
"""


def _card(label: str, value: str) -> str:
    return f'<div class="card"><div class="label">{label}</div><div class="value">{value}</div></div>'


def generate_report(result, figures: Dict[str, go.Figure], commentary=None) -> str:
    """Build a self-contained HTML report string from a PipelineResult.

    Plotly.js is inlined into the first chart so the file works offline.
    ``commentary`` is an optional user-supplied AICommentary object.
    """
    meta = result.metadata
    bench = result.benchmark
    parts = [f"<style>{_REPORT_CSS}</style>"]
    name = (meta.name or meta.ticker) if meta else "Unknown"
    ticker = meta.ticker if meta else ""
    parts.append(f"<h1>{name} ({ticker})</h1>")
    generated = dt.datetime.now().strftime("%d %b %Y %H:%M")
    bench_label = f"{bench.ticker} ({bench.rule})" if bench else "N/A"
    parts.append(
        f'<div class="sub">Benchmark: {bench_label} &nbsp;|&nbsp; '
        f"Generated: {generated} &nbsp;|&nbsp; Source: Yahoo Finance via yfinance "
        f"&nbsp;|&nbsp; Research aid only — not an approved pricing or risk model.</div>"
    )

    if meta:
        cur = meta.currency or ""
        vol = result.volatility
        cards = [
            _card("Price", fmt_price(meta.current_price, cur)),
            _card("Market cap", fmt_compact(meta.market_cap, cur)),
            _card("Trailing P/E", fmt_ratio(meta.trailing_pe)),
            _card("Beta (Yahoo)", fmt_ratio(meta.beta)),
            _card("52w range", f"{fmt_price(meta.week52_low)} – {fmt_price(meta.week52_high)}"),
            _card("21d YZ", fmt_vol(vol.get("latest", {}).get("yz_21d"))),
            _card("63d YZ", fmt_vol(vol.get("latest", {}).get("yz_63d"))),
            _card("252d YZ", fmt_vol(vol.get("latest", {}).get("yz_252d"))),
        ]
        if result.regression:
            cards += [
                _card("Systematic vol", fmt_vol(result.regression.systematic_vol)),
                _card("Idiosyncratic vol", fmt_vol(result.regression.idiosyncratic_vol)),
                _card("R²", fmt_ratio(result.regression.r_squared)),
            ]
        parts.append(f'<div class="cards">{"".join(cards)}</div>')

    include_js = True
    for fig in figures.values():
        if fig is None:
            continue
        parts.append('<div class="chart">')
        parts.append(fig.to_html(full_html=False, include_plotlyjs="inline" if include_js else False))
        parts.append("</div>")
        include_js = False

    if result.cash_flow is not None and not result.cash_flow.empty:
        parts.append("<h3>Cash-flow snapshot</h3>")
        parts.append(_cash_flow_html(result.cash_flow))
    if result.events is not None and not result.events.empty:
        parts.append("<h3>Recent large absolute return days</h3>")
        parts.append(_events_html(result.events, commentary))

    if result.vol_events is not None and not result.vol_events.empty:
        parts.append("<h3>Largest 3-day moves in 21d Yang-Zhang vol</h3>")
        parts.append(_vol_events_html(result.vol_events, commentary))

    if commentary is not None and commentary.available:
        parts.append(_commentary_html(commentary))

    dq = result.data_quality
    issues = dq.warnings + dq.errors
    if issues:
        items = "".join(f"<li>{w}</li>" for w in issues)
        parts.append(f'<div class="warnings"><b>Data-quality notes</b><ul>{items}</ul></div>')

    return "\n".join(parts)


def _cash_flow_html(table: pd.DataFrame) -> str:
    display = table.drop(index=["capex_raw"], errors="ignore").copy()
    display.index = ["Operating cash flow", "Capex (outflow)", "Free cash flow"][: len(display)]
    display.columns = [fmt_date(c) for c in display.columns]
    return display.map(lambda v: fmt_compact(v)).to_html()


def _note_text(notes: dict, date) -> str:
    import html as _html
    note = notes.get(pd.Timestamp(date).strftime("%Y-%m-%d"))
    if not note:
        return "—"
    text = note["headline"]
    if note.get("category"):
        text += f" [{note['category']}]"
    return _html.escape(text)


def _events_html(events: pd.DataFrame, commentary=None) -> str:
    from src.reporting.formatting import fmt_return
    notes = commentary.event_notes if commentary is not None else {}
    rows = []
    for date, row in events.iterrows():
        cells = (
            f"<tr><td>{fmt_date(date)}</td><td>{fmt_return(row['daily_return'])}</td>"
            f"<td>{fmt_ratio(row['zscore'])}</td><td>{fmt_return(row['open_to_close'])}</td>"
            f"<td>{fmt_return(row['overnight_gap'])}</td><td>{fmt_vol(row['yz_21d'])}</td>"
        )
        if notes:
            cells += f"<td>{_note_text(notes, date)}</td>"
        rows.append(cells + "</tr>")
    header = ("<tr><th>Date</th><th>Daily return</th><th>Z-score</th>"
              "<th>Open-to-close</th><th>Overnight gap</th><th>21d YZ</th>"
              + ("<th>Attribution (AI)</th>" if notes else "") + "</tr>")
    return f"<table>{header}{''.join(rows)}</table>"


def _vol_events_html(vol_events: pd.DataFrame, commentary=None) -> str:
    notes = commentary.vol_event_notes if commentary is not None else {}
    rows = []
    for date, row in vol_events.iterrows():
        cells = (f"<tr><td>{fmt_date(date)}</td><td>{fmt_vol(row['vol_before'])}</td>"
                 f"<td>{fmt_vol(row['vol_after'])}</td>"
                 f"<td>{row['change'] * 100:+.1f}</td>")
        if notes:
            cells += f"<td>{_note_text(notes, date)}</td>"
        rows.append(cells + "</tr>")
    header = ("<tr><th>Date</th><th>Vol before</th><th>Vol after</th><th>Δ (vol pts)</th>"
              + ("<th>Driver (AI)</th>" if notes else "") + "</tr>")
    return f"<table>{header}{''.join(rows)}</table>"


def _commentary_html(commentary) -> str:
    import html as _html

    from src.reporting.ai_commentary import DISCLAIMER
    parts = []
    if commentary.holders:
        parts.append("<h3>Top shareholders (AI)</h3><ul>")
        for h in commentary.holders:
            pct = f" ({h['pct']:.1f}%)" if h.get("pct") is not None else ""
            note = f" — {h['note']}" if h.get("note") else ""
            parts.append(f"<li><b>{_html.escape(h['name'])}</b>{pct}{_html.escape(note)}</li>")
        parts.append("</ul>")
    if commentary.gap_risk:
        parts.append("<h3>Gap risk (AI)</h3>")
        for side, label in [("up", "Gap-up risks"), ("down", "Gap-down risks")]:
            points = commentary.gap_risk.get(side, [])
            if points:
                parts.append(f"<b>{label}</b><ul>")
                parts.extend(f"<li>{_html.escape(p)}</li>" for p in points)
                parts.append("</ul>")
    if commentary.comparables:
        parts.append("<h3>Comparables (AI)</h3><ul>")
        for comp in commentary.comparables:
            name = f" — {comp['name']}" if comp.get("name") else ""
            rationale = f": {comp['rationale']}" if comp.get("rationale") else ""
            parts.append(f"<li><b>{_html.escape(comp['ticker'])}</b>"
                         f"{_html.escape(name)}{_html.escape(rationale)}</li>")
        parts.append("</ul>")
    if commentary.summary_md:
        parts.append("<h3>Qualitative commentary</h3>")
        parts.append('<div style="border:1px solid #ddd; border-radius:6px; '
                     'padding:12px 16px; white-space:pre-wrap; font-size:13px;">'
                     f"{_html.escape(commentary.summary_md)}</div>")
    parts.append(f'<p style="color:#888; font-size:11px;">{DISCLAIMER}</p>')
    return "\n".join(parts)


def export_html(result, figures: Dict[str, go.Figure], output_dir: Path, commentary=None) -> Path:
    """Write the HTML report to outputs/ and return its path."""
    output_dir.mkdir(parents=True, exist_ok=True)
    ticker = result.metadata.ticker if result.metadata else "unknown"
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = output_dir / f"{ticker.replace('.', '_')}_{stamp}.html"
    path.write_text(generate_report(result, figures, commentary), encoding="utf-8")
    return path


def export_processed_csv(result) -> bytes:
    """Zip of processed time series and tables as CSVs, returned as bytes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        vol = result.volatility
        if isinstance(vol.get("yang_zhang"), pd.DataFrame):
            zf.writestr("yang_zhang.csv", vol["yang_zhang"].to_csv())
        for key in ["stock_rv", "index_rv", "spread"]:
            series = vol.get(key)
            if isinstance(series, pd.Series):
                zf.writestr(f"{key}.csv", series.to_csv())
        for horizon, dist in result.return_distributions.items():
            returns = dist.get("returns")
            if isinstance(returns, pd.Series):
                zf.writestr(f"returns_{horizon}d.csv", returns.to_csv())
        if result.cash_flow is not None and not result.cash_flow.empty:
            zf.writestr("cash_flow.csv", result.cash_flow.to_csv())
        if result.events is not None and not result.events.empty:
            zf.writestr("events.csv", result.events.to_csv())
        income = result.income_statement.get("view")
        if isinstance(income, pd.DataFrame) and not income.empty:
            zf.writestr("income_statement.csv", income.to_csv())
    return buffer.getvalue()


def export_chart_png(fig: go.Figure) -> Optional[bytes]:
    """PNG bytes via kaleido, or None if static export is unavailable."""
    try:
        return fig.to_image(format="png", width=1200, height=600, scale=2)
    except Exception:
        return None
