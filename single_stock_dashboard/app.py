"""Streamlit interface for the single-stock volatility and fundamental risk
dashboard. Interface only: all calculation lives in src/ (PRD section 5)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.charts.distribution_charts import make_return_distribution_chart
from src.charts.fundamental_charts import make_balance_sheet_chart, make_income_statement_chart
from src.charts.iv_charts import make_iv_term_structure_chart
from src.charts.ownership_charts import make_ownership_chart
from src.charts.price_charts import make_price_chart
from src.charts.volatility_charts import make_rv_spread_chart, make_yang_zhang_chart
from src.data.benchmark import select_benchmark
from src.data.market_data import get_ticker_metadata
from src.data.options_data import get_iv_term_structure, sanitize_comp_ticker
from src.pipeline import load_benchmark_config, load_settings, run_pipeline
from src.reporting import export as report_export
from src.reporting.ai_commentary import DISCLAIMER, build_ai_prompt, parse_commentary_file
from src.reporting.formatting import (
    fmt_compact,
    fmt_date,
    fmt_price,
    fmt_ratio,
    fmt_return,
    fmt_vol,
)

st.set_page_config(page_title="Single-Stock Risk Dashboard", layout="wide",
                   initial_sidebar_state="expanded")

# One fixed visual template for every ticker: metric cards with hairline
# borders, quieter captions, tighter top padding.
st.markdown("""
<style>
.block-container { padding-top: 2.2rem; padding-bottom: 2rem; }
[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid rgba(11, 11, 11, 0.10);
    border-radius: 8px;
    padding: 10px 14px;
}
[data-testid="stMetricLabel"] { width: 100%; }
[data-testid="stMetricLabel"] p {
    font-size: 0.78rem; color: #52514e;
    white-space: normal; overflow: visible; text-overflow: clip;
}
[data-testid="stMetricValue"] { font-size: 1.45rem; }
/* Compact, borderless metrics inside the vol-decomposition side panel. */
.st-key-decomp_panel [data-testid="stMetric"] {
    border: none; background: transparent; padding: 2px 0 6px 0;
}
.st-key-decomp_panel [data-testid="stMetricValue"] { font-size: 1.15rem; }
.st-key-decomp_panel [data-testid="stMetricLabel"] p { font-size: 0.72rem; }
h1 { letter-spacing: -0.02em; }
h3 { letter-spacing: -0.01em; }
[data-testid="stSidebar"] [data-testid="stHeading"] { margin-top: 0.4rem; }
</style>
""", unsafe_allow_html=True)

SETTINGS = load_settings()
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"


@st.cache_data(ttl=SETTINGS["cache"]["price_ttl"], show_spinner="Retrieving data and calculating analytics...")
def cached_run(ticker: str, benchmark_override: str | None):
    return run_pipeline(ticker, benchmark_override)


@st.cache_data(ttl=SETTINGS["cache"]["price_ttl"], show_spinner=False)
def cached_iv_term_structure(ticker: str):
    cfg = SETTINGS.get("comparables", {})
    return get_iv_term_structure(ticker, max_expiries=cfg.get("max_expiries", 8),
                                 max_days=cfg.get("max_days", 400))


@st.cache_data(ttl=SETTINGS["cache"]["metadata_ttl"])
def preview_benchmark(ticker: str) -> str:
    """Best-effort preview of the automatic benchmark for the sidebar."""
    try:
        meta = get_ticker_metadata(ticker)
        return select_benchmark(meta, load_benchmark_config()).ticker
    except Exception:
        return load_benchmark_config().get("default", "^GSPC")


# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
with st.sidebar:
    st.header("Analysis inputs")
    ticker = st.text_input("Ticker", value="", placeholder="e.g. AAPL, 0005.HK, 7203.T").strip().upper()

    auto_bench = preview_benchmark(ticker) if ticker else ""
    if ticker:
        st.caption(f"Automatic benchmark: **{auto_bench or 'N/A'}**")
    benchmark_override = st.text_input(
        "Benchmark override (optional)", value="",
        help="Leave blank to use the automatic mapping.").strip().upper()

    st.caption(f"Regression lookback: {SETTINGS['regression']['lookback']} trading days · "
               f"History target: {SETTINGS['data']['history_period']}")
    run_clicked = st.button("Run analysis", type="primary", width="stretch")

    st.divider()
    st.subheader("AI commentary")
    st.caption("Generate commentary in an external AI assistant (download the "
               "prompt from Export after a run), then drop the reply here as "
               ".json, .md or .txt.")
    uploaded_commentary = st.file_uploader(
        "Upload AI reply", type=["json", "md", "txt"], label_visibility="collapsed")

commentary = None
if uploaded_commentary is not None:
    commentary = parse_commentary_file(uploaded_commentary.name, uploaded_commentary.getvalue())

if run_clicked and ticker:
    st.session_state["run_args"] = (ticker, benchmark_override or None)
elif run_clicked:
    st.sidebar.error("Enter a ticker first.")

if "run_args" not in st.session_state:
    st.title("Single-Stock Volatility and Fundamental Risk Dashboard")
    st.markdown(
        "Enter a listed-equity ticker in the sidebar and click **Run analysis**.\n\n"
        "The dashboard shows realized volatility (Yang-Zhang 21/63/252d), return "
        "distributions with Student-t overlays, the 30-day realized-volatility spread "
        "versus a benchmark index, systematic/idiosyncratic volatility, a four-period "
        "financial view, balance-sheet reconciliation, cash flow, and recent large "
        "downside days.\n\n"
        "*Data source: Yahoo Finance via yfinance. Research aid only — not an approved "
        "pricing or risk model.*")
    st.stop()

result = cached_run(*st.session_state["run_args"])

if result.error:
    st.error(result.error)
    st.stop()

meta = result.metadata
bench = result.benchmark
currency = meta.currency or ""
dq = result.data_quality

# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
bench_source = "manual override" if bench.is_manual else f"automatic — {bench.rule}"
last_date = result.prices.index.max() if result.prices is not None else None
st.title(f"{meta.name or meta.ticker} ({meta.ticker})")
st.caption(
    f"{meta.exchange or 'Exchange N/A'} · {currency or 'Currency N/A'} · "
    f"{meta.sector or 'Sector N/A'} · Benchmark: **{bench.ticker}** ({bench_source}) · "
    f"Data through {fmt_date(last_date)}")

if dq.errors:
    for err in dq.errors:
        st.warning(err)

# ----------------------------------------------------------------------------
# Row 1: summary cards (two rows of four + volatility row)
# ----------------------------------------------------------------------------
latest_vol = result.volatility.get("latest", {})
reg = result.regression

st.markdown("")  # breathing room between header and cards
row1 = st.columns(4)
row1[0].metric("Current price", fmt_price(meta.current_price, currency))
row1[1].metric("Market cap", fmt_compact(meta.market_cap, currency))
row1[2].metric("Trailing P/E", fmt_ratio(meta.trailing_pe))
beta_label = "Beta (Yahoo)" if meta.beta is not None else "Beta (calculated)"
beta_value = meta.beta if meta.beta is not None else (reg.beta if reg else None)
row1[3].metric(beta_label, fmt_ratio(beta_value))

row2 = st.columns(4)
row2[0].metric("52-week range", f"{fmt_price(meta.week52_low)} – {fmt_price(meta.week52_high)}")
row2[1].metric("Latest 21d YZ", fmt_vol(latest_vol.get("yz_21d")))
row2[2].metric("Latest 63d YZ", fmt_vol(latest_vol.get("yz_63d")))
row2[3].metric("Latest 252d YZ", fmt_vol(latest_vol.get("yz_252d")))

st.divider()

# ----------------------------------------------------------------------------
# Row 2: Yang-Zhang chart + vol decomposition metrics
# ----------------------------------------------------------------------------
st.subheader("Volatility & benchmark comparison")
chart_years = SETTINGS.get("display", {}).get("chart_years", 5)
col_yz, col_metrics, col_spread = st.columns([2, 1, 2], gap="medium")
with col_yz:
    fig_yz = make_yang_zhang_chart(result.volatility.get("yang_zhang", pd.DataFrame()),
                                   height=380, display_years=chart_years)
    st.plotly_chart(fig_yz, width="stretch")
with col_metrics:
    with st.container(border=True, key="decomp_panel"):
        st.markdown("**Vol decomposition**")
        if reg:
            m1, m2 = st.columns(2)
            m1.metric("Systematic", fmt_vol(reg.systematic_vol))
            m2.metric("Idiosync.", fmt_vol(reg.idiosyncratic_vol))
            m3, m4 = st.columns(2)
            m3.metric("R²", fmt_ratio(reg.r_squared))
            m4.metric("Beta", fmt_ratio(reg.beta))
        else:
            st.info("Insufficient data for the market-model regression.")
        st.metric("30d RV spread", fmt_vol(latest_vol.get("rv_spread")))
        st.caption(f"Market model vs {bench.ticker}, "
                   f"{SETTINGS['regression']['lookback']}d. "
                   "σ²(stock) ≈ σ²(sys) + σ²(idio).")
with col_spread:
    # Toggle sits under the chart; its state is read via session_state so the
    # chart (rendered first) still reflects the current value.
    show_components = st.session_state.get("rv_toggle", False)
    fig_spread = make_rv_spread_chart(
        result.volatility.get("spread"),
        result.volatility.get("stock_rv"),
        result.volatility.get("index_rv"),
        benchmark_name=bench.ticker,
        height=380,
        display_years=chart_years,
        show_components=show_components)
    st.plotly_chart(fig_spread, width="stretch")
    st.toggle("Show stock and benchmark RV lines", key="rv_toggle")

st.divider()

# ----------------------------------------------------------------------------
# Return distributions: four across, compact
# ----------------------------------------------------------------------------
st.subheader("Return distributions")
st.caption("Simple percentage returns, overlapping observations, with maximum-likelihood "
           "Student-t density overlays.")
dist_figs = {}
horizons = SETTINGS["returns"]["horizons"]
grid_cols = st.columns(len(horizons))
for i, horizon in enumerate(horizons):
    dist = result.return_distributions.get(horizon)
    if dist is None:
        continue
    fig = make_return_distribution_chart(dist["returns"], horizon, dist["fit"],
                                         dist["grid"], height=260)
    dist_figs[f"dist_{horizon}d"] = fig
    grid_cols[i].plotly_chart(fig, width="stretch")

st.divider()

# ----------------------------------------------------------------------------
# Row 5: fundamentals
# ----------------------------------------------------------------------------
st.subheader("Fundamentals")
col_income, col_balance = st.columns(2, gap="medium")
with col_income:
    fig_income = make_income_statement_chart(result.income_statement, currency)
    st.plotly_chart(fig_income, width="stretch")
with col_balance:
    fig_balance = make_balance_sheet_chart(result.balance_sheet)
    st.plotly_chart(fig_balance, width="stretch")

st.divider()

# ----------------------------------------------------------------------------
# Row 6: cash flow + events
# ----------------------------------------------------------------------------
col_cf, col_events = st.columns(2, gap="medium")
with col_cf:
    st.markdown("#### Cash-flow snapshot")
    freq = dq.statement_frequency.get("cashflow") or "unknown frequency"
    st.caption(f"{str(freq).capitalize()} data. Capex shown as positive outflow magnitude; "
               "FCF = OCF − |capex| where not reported.")
    if result.cash_flow is not None and not result.cash_flow.empty:
        display = result.cash_flow.drop(index=["capex_raw"], errors="ignore").copy()
        display.index = ["Operating cash flow", "Capex (outflow)", "Free cash flow"][: len(display)]
        display.columns = [fmt_date(c) for c in display.columns]
        st.dataframe(display.map(lambda v: fmt_compact(v)), width="stretch")
    else:
        st.info("Cash-flow data unavailable.")

def _render_ai_event_notes(dates, notes: dict, label: str) -> None:
    """Bullets of AI-attributed headline + category for a set of event dates."""
    lines = []
    for date in dates:
        note = notes.get(pd.Timestamp(date).strftime("%Y-%m-%d"))
        if note:
            category = f" `{note['category']}`" if note.get("category") else ""
            lines.append(f"- **{fmt_date(date)}**{category} — {note['headline']}")
    if lines:
        st.markdown(f"**{label}:**\n" + "\n".join(lines))
        st.caption(DISCLAIMER)


with col_events:
    st.markdown("#### Recent large absolute return days")
    st.caption(f"Daily simple returns with |z-score| ≥ {SETTINGS['events']['zscore_threshold']} "
               "(either direction) vs a rolling 252d mean/std (shifted one day). "
               "Three most recent shown.")
    if result.events is not None and not result.events.empty:
        events = result.events.copy()
        events_display = pd.DataFrame({
            "Date": [fmt_date(d) for d in events.index],
            "Return": [fmt_return(v) for v in events["daily_return"]],
            "Z-score": [fmt_ratio(v) for v in events["zscore"]],
            "Open→close": [fmt_return(v) for v in events["open_to_close"]],
            "Overnight": [fmt_return(v) for v in events["overnight_gap"]],
            "21d YZ": [fmt_vol(v) for v in events["yz_21d"]],
        })
        st.dataframe(events_display, width="stretch", hide_index=True)
        if commentary is not None:
            _render_ai_event_notes(events.index, commentary.event_notes,
                                   "Attribution (AI)")
    else:
        st.info("No daily returns met the z-score threshold.")

st.divider()

# ----------------------------------------------------------------------------
# Vol-spike events + ownership structure
# ----------------------------------------------------------------------------
col_vol_events, col_ownership = st.columns(2, gap="medium")
with col_vol_events:
    st.markdown("#### Largest 3-day vol moves (21d YZ)")
    st.caption(f"Three largest distinct absolute changes in 21d Yang–Zhang vol over "
               f"{SETTINGS['vol_events']['change_window']} trading days, newest first.")
    if result.vol_events is not None and not result.vol_events.empty:
        ve = result.vol_events
        ve_display = pd.DataFrame({
            "Date": [fmt_date(d) for d in ve.index],
            "Vol before": [fmt_vol(v) for v in ve["vol_before"]],
            "Vol after": [fmt_vol(v) for v in ve["vol_after"]],
            "Δ (vol pts)": [f"{v * 100:+.1f}" for v in ve["change"]],
        })
        st.dataframe(ve_display, width="stretch", hide_index=True)
        if commentary is not None:
            _render_ai_event_notes(ve.index, commentary.vol_event_notes,
                                   "Driver (AI)")
    else:
        st.info("No distinct vol spikes identified.")

with col_ownership:
    st.markdown("#### Ownership")
    fig_ownership = make_ownership_chart(result.holders, height=280)
    st.plotly_chart(fig_ownership, width="stretch")
    if commentary is not None and commentary.holders:
        holder_lines = []
        for h in commentary.holders:
            pct = f" ({h['pct']:.1f}%)" if h.get("pct") is not None else ""
            note = f" — {h['note']}" if h.get("note") else ""
            holder_lines.append(f"- **{h['name']}**{pct}{note}")
        st.markdown("**Top shareholders (AI):**\n" + "\n".join(holder_lines))
        st.caption(DISCLAIMER)

# ----------------------------------------------------------------------------
# Gap risk (AI-supplied)
# ----------------------------------------------------------------------------
if commentary is not None and commentary.gap_risk:
    st.divider()
    st.subheader("Gap risk")
    col_up, col_down = st.columns(2, gap="medium")
    with col_up:
        with st.container(border=True):
            st.markdown("**▲ Gap-up risks**")
            for point in commentary.gap_risk.get("up", []):
                st.markdown(f"- {point}")
    with col_down:
        with st.container(border=True):
            st.markdown("**▼ Gap-down risks**")
            for point in commentary.gap_risk.get("down", []):
                st.markdown(f"- {point}")
    st.caption(DISCLAIMER)

# ----------------------------------------------------------------------------
# Comparables + implied-vol term structures (AI-proposed, yfinance-pulled)
# ----------------------------------------------------------------------------
fig_iv = None
if commentary is not None and commentary.comparables:
    st.divider()
    st.subheader("Comparables & implied-vol benchmark")
    comp_rows, comp_tickers = [], []
    for comp in commentary.comparables:
        clean = sanitize_comp_ticker(comp["ticker"])
        if clean:
            comp_tickers.append(clean)
            comp_rows.append({"Ticker": clean, "Name": comp.get("name", ""),
                              "Rationale (AI)": comp.get("rationale", "")})
    if comp_rows:
        st.dataframe(pd.DataFrame(comp_rows), width="stretch", hide_index=True)
        st.caption(DISCLAIMER)
        with st.spinner("Pulling option chains for comparables..."):
            term_structures = {}
            target_ts = cached_iv_term_structure(meta.ticker)
            if not target_ts.empty:
                term_structures[meta.ticker] = target_ts
            for comp_ticker in comp_tickers:
                if comp_ticker != meta.ticker:
                    term_structures[comp_ticker] = cached_iv_term_structure(comp_ticker)
        fig_iv = make_iv_term_structure_chart(term_structures, target_ticker=meta.ticker)
        st.plotly_chart(fig_iv, width="stretch")
        st.caption("Use the comps' listed-option term structures to triangulate where "
                   f"{meta.ticker} implied vol should price; compare levels against its "
                   "realized vol above.")
    else:
        st.warning("No valid comparable tickers found in the AI reply.")

# ----------------------------------------------------------------------------
# Qualitative commentary (user-supplied AI reply, optional)
# ----------------------------------------------------------------------------
if commentary is not None:
    st.divider()
    st.subheader("Qualitative commentary")
    for warning in commentary.warnings:
        st.warning(warning)
    if commentary.summary_md:
        with st.container(border=True):
            st.markdown(commentary.summary_md)
    elif not commentary.event_notes:
        st.info("The uploaded file contained no usable commentary.")
    st.caption(DISCLAIMER)

# ----------------------------------------------------------------------------
# Price history (secondary, in expander)
# ----------------------------------------------------------------------------
with st.expander("Price history"):
    fig_price = make_price_chart(result.prices, meta.ticker, currency)
    st.plotly_chart(fig_price, width="stretch")

# ----------------------------------------------------------------------------
# Data quality expander
# ----------------------------------------------------------------------------
with st.expander("Data quality, fallbacks and methodology"):
    left, right = st.columns(2)
    with left:
        st.markdown(f"**Benchmark mapping rule:** {dq.benchmark_rule}")
        st.markdown(f"**Statement frequency:** {dq.statement_frequency}")
        st.markdown(f"**Retrieval timestamp:** {dq.retrieval_timestamp}")
        st.markdown(f"**Observation counts:** {dq.observation_counts}")
    with right:
        if dq.missing_fields:
            st.markdown("**Missing fields:** " + ", ".join(dq.missing_fields))
        if dq.fallbacks_used:
            st.markdown("**Fallbacks used:**")
            for f in dq.fallbacks_used:
                st.markdown(f"- {f}")
    if dq.warnings:
        st.markdown("**Warnings:**")
        for w in dq.warnings:
            st.markdown(f"- {w}")
    st.markdown("See `methodology.md` for formula definitions. Data: Yahoo Finance via "
                "yfinance — research aid only, not an approved pricing or risk model.")

# ----------------------------------------------------------------------------
# Export
# ----------------------------------------------------------------------------
st.sidebar.divider()
st.sidebar.subheader("Export")
figures = {"yang_zhang": fig_yz, "rv_spread": fig_spread, **dist_figs,
           "income": fig_income, "balance": fig_balance,
           "ownership": fig_ownership}
if fig_iv is not None:
    figures["iv_term_structure"] = fig_iv

st.sidebar.download_button(
    "Download AI prompt (.md)", build_ai_prompt(result),
    file_name=f"{meta.ticker.replace('.', '_')}_ai_prompt.md",
    mime="text/markdown", width="stretch",
    help="Paste this into an external AI assistant, then upload its reply above.")

if st.sidebar.button("Generate HTML report", width="stretch"):
    path = report_export.export_html(result, figures, OUTPUT_DIR, commentary=commentary)
    st.sidebar.success(f"Saved: {path.name}")
    st.sidebar.download_button("Download HTML report", path.read_bytes(),
                               file_name=path.name, mime="text/html",
                               width="stretch")

st.sidebar.download_button(
    "Download processed data (CSV zip)",
    report_export.export_processed_csv(result),
    file_name=f"{meta.ticker.replace('.', '_')}_processed.zip",
    mime="application/zip", width="stretch")

png = report_export.export_chart_png(fig_yz)
if png:
    st.sidebar.download_button("Download YZ chart (PNG)", png,
                               file_name=f"{meta.ticker.replace('.', '_')}_yang_zhang.png",
                               mime="image/png", width="stretch")
else:
    st.sidebar.caption("PNG export unavailable (kaleido not working on this machine).")
