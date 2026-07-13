"""End-to-end analytics pipeline (PRD section 12).

Each stage is wrapped so a failure in one section degrades gracefully and
never prevents other sections from rendering. The result is one structured
``PipelineResult`` object.
"""
from __future__ import annotations

import datetime as dt
import json
import logging
from pathlib import Path
from typing import Optional

import pandas as pd
import yaml

from src.analytics import financials
from src.analytics.drawdowns import build_event_table, calculate_rolling_return_zscore
from src.analytics.regression import (
    align_stock_index_returns,
    calculate_vol_decomposition,
    run_market_model,
)
from src.analytics.returns import (
    build_distribution_grid,
    calculate_log_returns,
    calculate_simple_returns,
    fit_student_t,
)
from src.analytics.volatility import (
    calculate_rolling_realized_vol,
    calculate_rv_spread,
    select_vol_spikes,
)
from src.analytics.yang_zhang import calculate_rolling_yang_zhang
from src.data.benchmark import select_benchmark
from src.data.fundamentals import get_financial_statements
from src.data.holders import get_ownership
from src.data.market_data import get_price_history, get_ticker_metadata
from src.validation import checks
from src.validation.schemas import DataQuality, PipelineResult

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"
LOGS_DIR = PROJECT_ROOT / "logs"

logger = logging.getLogger("pipeline")


def load_settings() -> dict:
    with open(CONFIG_DIR / "settings.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_benchmark_config() -> dict:
    with open(CONFIG_DIR / "benchmark_map.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_pipeline(ticker: str, benchmark_override: Optional[str] = None) -> PipelineResult:
    """Run the full analysis for one ticker. Never raises: fatal problems are
    reported on ``result.error``; section-level problems land in data_quality."""
    settings = load_settings()
    dq = DataQuality(retrieval_timestamp=dt.datetime.now().isoformat(timespec="seconds"))
    result = PipelineResult(data_quality=dq, settings=settings)

    ticker = ticker.strip().upper()

    # --- Metadata -----------------------------------------------------------
    result.metadata = get_ticker_metadata(ticker)
    for field in ["name", "current_price", "market_cap", "trailing_pe", "beta", "sector"]:
        if getattr(result.metadata, field) is None:
            dq.missing(field)
    if result.metadata.quote_type and result.metadata.quote_type.upper() not in ("EQUITY", "ETF"):
        result.error = (f"Unsupported quote type '{result.metadata.quote_type}' for {ticker}. "
                        "Only listed equities are supported.")
        return result

    # --- Benchmark mapping --------------------------------------------------
    bench_config = load_benchmark_config()
    result.benchmark = select_benchmark(result.metadata, bench_config, benchmark_override)
    dq.benchmark_rule = result.benchmark.rule

    # --- Prices -------------------------------------------------------------
    period = settings["data"]["history_period"]
    prices = get_price_history(ticker, period=period)
    if prices.empty:
        result.error = (f"No price history returned for '{ticker}'. "
                        "The ticker may be invalid, delisted, or unsupported.")
        return result
    try:
        dq.warnings.extend(checks.check_price_history(prices, ticker))
    except ValueError as exc:
        result.error = str(exc)
        return result
    prices = checks.clean_price_history(prices)
    result.prices = prices
    dq.observation_counts["stock_price_rows"] = len(prices)

    bench_prices = get_price_history(result.benchmark.ticker, period=period)
    if bench_prices.empty:
        dq.error(f"Benchmark '{result.benchmark.ticker}' returned no history; "
                 "benchmark-relative metrics unavailable.")
    else:
        try:
            dq.warnings.extend(checks.check_price_history(bench_prices, result.benchmark.ticker))
            bench_prices = checks.clean_price_history(bench_prices)
            result.benchmark_prices = bench_prices
            dq.observation_counts["benchmark_price_rows"] = len(bench_prices)
            dq.warnings.extend(checks.check_overlap(
                prices, bench_prices, settings["regression"]["min_observations"]))
        except ValueError as exc:
            dq.error(f"Benchmark data check failed: {exc}")
            result.benchmark_prices = None

    # --- Statements ---------------------------------------------------------
    statements = None
    try:
        statements = get_financial_statements(ticker)
        dq.statement_frequency = {
            "income": statements.income_frequency,
            "balance": statements.balance_frequency,
            "cashflow": statements.cashflow_frequency,
        }
        for name in ["income", "balance", "cashflow"]:
            frame = getattr(statements, name)
            dq.warnings.extend(checks.check_statement(frame, name))
            if getattr(statements, f"{name}_frequency") == "annual":
                dq.fallback(f"{name} statement: quarterly unavailable, using annual.")
    except Exception as exc:
        dq.error(f"Financial-statement retrieval failed: {exc}")

    # --- Analytics sections (each isolated) ---------------------------------
    _safe(_volatility_section, result, settings, dq, section="volatility")
    _safe(_distribution_section, result, settings, dq, section="return distributions")
    _safe(_regression_section, result, settings, dq, section="regression")
    _safe(_events_section, result, settings, dq, section="events")
    _safe(_vol_events_section, result, settings, dq, section="volatility events")
    _safe(_ownership_section, result, settings, dq, section="ownership")
    if statements is not None:
        _safe(_fundamentals_section, result, statements, dq, section="fundamentals")

    _write_audit_log(result)
    return result


def _safe(func, *args, section: str, **kwargs) -> None:
    """Run a section, converting any exception into a data-quality error."""
    dq = args[-1] if isinstance(args[-1], DataQuality) else args[0].data_quality
    try:
        func(*args, **kwargs)
    except Exception as exc:
        logger.exception("Section '%s' failed", section)
        dq.error(f"Section '{section}' failed: {exc}")


def _volatility_section(result: PipelineResult, settings: dict, dq: DataQuality) -> None:
    prices = result.prices
    vol_cfg = settings["volatility"]
    ann = vol_cfg["annualization_days"]
    min_history = settings["data"]["min_history_days"]

    yz = pd.DataFrame(index=prices.index)
    for window in vol_cfg["yang_zhang_windows"]:
        if window >= 252 and len(prices) < min_history:
            dq.warn(f"Only {len(prices)} observations (<{min_history}); "
                    f"{window}d Yang-Zhang unavailable.")
            continue
        series = calculate_rolling_yang_zhang(prices, window, ann)
        if series.notna().any():
            yz[f"yz_{window}d"] = series
        else:
            dq.warn(f"{window}d Yang-Zhang could not be calculated (insufficient data).")

    latest = {col: (yz[col].dropna().iloc[-1] if yz[col].notna().any() else None)
              for col in yz.columns}

    rv_window = vol_cfg["realized_vol_window"]
    stock_rv = calculate_rolling_realized_vol(
        calculate_log_returns(prices["Close"]), rv_window, ann)
    index_rv = spread = None
    if result.benchmark_prices is not None:
        index_rv = calculate_rolling_realized_vol(
            calculate_log_returns(result.benchmark_prices["Close"]), rv_window, ann)
        spread = calculate_rv_spread(stock_rv, index_rv)
        if spread.dropna().empty:
            dq.warn("30d RV spread is empty (insufficient stock/benchmark overlap).")
        else:
            latest["rv_spread"] = spread.dropna().iloc[-1]
    else:
        dq.warn("Benchmark prices unavailable; 30d RV spread not calculated.")

    result.volatility = {"yang_zhang": yz, "stock_rv": stock_rv,
                         "index_rv": index_rv, "spread": spread, "latest": latest}


def _distribution_section(result: PipelineResult, settings: dict, dq: DataQuality) -> None:
    close = result.prices["Close"]
    min_obs = settings["returns"]["min_obs_for_t_fit"]
    distributions = {}
    for horizon in settings["returns"]["horizons"]:
        returns = calculate_simple_returns(close, horizon).dropna()
        fit = fit_student_t(returns, min_obs=min_obs)
        if not fit.success:
            dq.warn(f"{horizon}d returns: {fit.message}")
        grid = build_distribution_grid(returns, fit)
        distributions[horizon] = {"returns": returns, "fit": fit, "grid": grid}
        dq.observation_counts[f"returns_{horizon}d"] = len(returns)
    result.return_distributions = distributions


def _regression_section(result: PipelineResult, settings: dict, dq: DataQuality) -> None:
    if result.benchmark_prices is None:
        dq.warn("Regression skipped: benchmark prices unavailable.")
        return
    reg_cfg = settings["regression"]
    stock_ret = calculate_simple_returns(result.prices["Close"], 1)
    index_ret = calculate_simple_returns(result.benchmark_prices["Close"], 1)
    aligned = align_stock_index_returns(stock_ret, index_ret)
    dq.observation_counts["aligned_returns"] = len(aligned)

    regression = run_market_model(
        aligned, lookback=reg_cfg["lookback"],
        min_observations=reg_cfg["min_observations"],
        annualization_days=settings["volatility"]["annualization_days"])
    if regression is None:
        dq.warn(f"Insufficient aligned observations ({len(aligned)}) for the market model "
                f"(minimum {reg_cfg['min_observations']}).")
        return
    result.regression = calculate_vol_decomposition(
        regression, settings["volatility"]["annualization_days"])
    if result.metadata.beta is None:
        dq.fallback("Yahoo beta missing; regression beta shown instead (labelled as calculated).")


def _events_section(result: PipelineResult, settings: dict, dq: DataQuality) -> None:
    ev_cfg = settings["events"]
    prices = result.prices
    daily = calculate_simple_returns(prices["Close"], 1)
    zscores = calculate_rolling_return_zscore(
        daily, window=ev_cfg["zscore_window"], min_periods=ev_cfg["zscore_min_periods"])
    yz = result.volatility.get("yang_zhang", pd.DataFrame())
    yz21 = yz["yz_21d"] if "yz_21d" in yz.columns else pd.Series(index=prices.index, dtype=float)
    result.events = build_event_table(
        prices, daily, zscores, yz21,
        threshold=ev_cfg["zscore_threshold"], n=ev_cfg["max_events"])
    if result.events.empty:
        dq.warn(f"No daily returns with z-score <= {ev_cfg['zscore_threshold']} found.")


def _vol_events_section(result: PipelineResult, settings: dict, dq: DataQuality) -> None:
    """Largest recent 3-day moves in the 21d Yang-Zhang series.

    Detection is restricted to the same trailing window the charts display
    (settings display.chart_years) so 'most recent largest' stays recent.
    """
    cfg = settings["vol_events"]
    yz = result.volatility.get("yang_zhang", pd.DataFrame())
    if "yz_21d" not in yz.columns:
        dq.warn("Vol-spike detection skipped: 21d Yang-Zhang unavailable.")
        return
    series = yz["yz_21d"].dropna()
    years = settings.get("display", {}).get("chart_years")
    if years and not series.empty:
        series = series[series.index >= series.index.max() - pd.DateOffset(years=years)]
    result.vol_events = select_vol_spikes(
        series, change_window=cfg["change_window"],
        n=cfg["n_events"], min_separation=cfg["min_separation"])
    if result.vol_events.empty:
        dq.warn("No 21d Yang-Zhang vol spikes could be identified.")


def _ownership_section(result: PipelineResult, settings: dict, dq: DataQuality) -> None:
    ownership = get_ownership(result.metadata.ticker)
    for w in ownership.get("warnings", []):
        dq.warn(f"Ownership: {w}")
    if ownership.get("institution_pct") is None and ownership.get("insider_pct") is None:
        dq.warn("Ownership split unavailable from Yahoo Finance.")
    result.holders = ownership


def _fundamentals_section(result: PipelineResult, statements, dq: DataQuality) -> None:
    currency = result.metadata.currency if result.metadata else None

    if statements.income is not None:
        income_view = financials.build_income_statement_view(
            statements.income, statements.income_frequency or "quarterly")
        for w in income_view["warnings"]:
            dq.warn(f"Income statement: {w}")
        op = income_view["operating_metric"]
        if op.available and op.label != "EBITDA":
            dq.fallback(f"Operating metric: EBITDA unavailable, using '{op.label}'.")
        result.income_statement = income_view
    else:
        dq.warn("Income statement unavailable.")

    if statements.balance is not None:
        snapshot = financials.build_balance_sheet_snapshot(
            statements.balance, currency, statements.balance_frequency or "quarterly")
        for w in snapshot.warnings:
            dq.warn(f"Balance sheet: {w}")
        for note in snapshot.derivations:
            dq.fallback(f"Balance sheet: {note}")
        result.balance_sheet = snapshot
    else:
        dq.warn("Balance sheet unavailable.")

    if statements.cashflow is not None:
        table, cf_warnings = financials.build_cash_flow_view(statements.cashflow)
        for w in cf_warnings:
            dq.warn(f"Cash flow: {w}")
        result.cash_flow = table
    else:
        dq.warn("Cash-flow statement unavailable.")


def _write_audit_log(result: PipelineResult) -> None:
    """Append a JSON audit record per run (PRD section 14)."""
    try:
        import yfinance

        LOGS_DIR.mkdir(exist_ok=True)
        prices = result.prices
        record = {
            "timestamp": result.data_quality.retrieval_timestamp,
            "ticker": result.metadata.ticker if result.metadata else None,
            "benchmark": result.benchmark.ticker if result.benchmark else None,
            "benchmark_rule": result.data_quality.benchmark_rule,
            "yfinance_version": yfinance.__version__,
            "data_start": str(prices.index.min().date()) if prices is not None and len(prices) else None,
            "data_end": str(prices.index.max().date()) if prices is not None and len(prices) else None,
            "row_counts": result.data_quality.observation_counts,
            "missing_fields": result.data_quality.missing_fields,
            "fallbacks_used": result.data_quality.fallbacks_used,
            "warnings": result.data_quality.warnings,
            "errors": result.data_quality.errors,
            "fatal_error": result.error,
        }
        log_path = LOGS_DIR / f"runs_{dt.date.today().isoformat()}.jsonl"
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
    except Exception:
        logger.exception("Failed to write audit log")
