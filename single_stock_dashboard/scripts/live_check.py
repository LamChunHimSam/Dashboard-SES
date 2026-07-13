"""Light live acceptance check: run the full pipeline against real tickers
and print a section-by-section status summary. Requires internet access.

Usage: python scripts/live_check.py [TICKER ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from src.charts.distribution_charts import make_return_distribution_chart
from src.charts.fundamental_charts import make_balance_sheet_chart, make_income_statement_chart
from src.charts.volatility_charts import make_rv_spread_chart, make_yang_zhang_chart
from src.pipeline import run_pipeline
from src.reporting import export as report_export

DEFAULT_TICKERS = ["AAPL", "0005.HK", "RIVN"]


def check(ticker: str) -> bool:
    print(f"\n{'=' * 70}\n{ticker}\n{'=' * 70}")
    result = run_pipeline(ticker)
    if result.error:
        print(f"FATAL: {result.error}")
        return False

    meta = result.metadata
    print(f"name={meta.name!r} exchange={meta.exchange} currency={meta.currency} "
          f"quote_type={meta.quote_type}")
    print(f"benchmark={result.benchmark.ticker} rule={result.benchmark.rule}")
    print(f"price rows: stock={len(result.prices)} "
          f"benchmark={len(result.benchmark_prices) if result.benchmark_prices is not None else 0}")

    vol = result.volatility
    latest = vol.get("latest", {})
    print("latest vols:", {k: (f"{v:.1%}" if v is not None else None) for k, v in latest.items()})

    for h, dist in result.return_distributions.items():
        fit = dist["fit"]
        print(f"  {h}d returns: n={len(dist['returns'])} t_fit={'OK' if fit.success else fit.message}")

    reg = result.regression
    if reg:
        print(f"regression: beta={reg.beta:.2f} R2={reg.r_squared:.2f} "
              f"sys={reg.systematic_vol:.1%} idio={reg.idiosyncratic_vol:.1%} n={reg.n_obs}")
    else:
        print("regression: unavailable")

    inc = result.income_statement
    if inc and not inc.get("view", pd.DataFrame()).empty:
        op = inc["operating_metric"]
        print(f"income: {len(inc['view'])} periods {inc['labels']} "
              f"operating_metric={op.label} freq={inc['frequency']}")
    else:
        print("income: unavailable")

    bs = result.balance_sheet
    if bs and bs.period is not None:
        pct = f"{bs.mismatch_pct:.2%}" if bs.mismatch_pct is not None else "n/a"
        print(f"balance: period={bs.period.date()} status={bs.status} mismatch={pct}")
    else:
        print("balance: unavailable")

    cf = result.cash_flow
    print(f"cashflow: {0 if cf is None else cf.shape[1]} periods")
    print(f"events: {0 if result.events is None else len(result.events)} rows")
    if result.events is not None and not result.events.empty:
        for date, row in result.events.iterrows():
            print(f"  {date.date()}: ret={row['daily_return']:+.2%} z={row['zscore']:.2f}")

    if result.vol_events is not None and not result.vol_events.empty:
        print("vol spikes (21d YZ, 3d change):")
        for date, row in result.vol_events.iterrows():
            print(f"  {date.date()}: {row['vol_before']:.1%} -> {row['vol_after']:.1%} "
                  f"({row['change'] * 100:+.1f} pts)")
    h = result.holders or {}
    inst = h.get("institution_pct")
    print(f"ownership: inst={inst:.1%}" if inst is not None else "ownership: unavailable",
          f"insider={h.get('insider_pct', 0) or 0:.1%}",
          f"retail={h.get('retail_pct', 0) or 0:.1%}",
          f"top_institutions={len(h.get('top_institutions', []))}")

    dq = result.data_quality
    print(f"warnings ({len(dq.warnings)}):")
    for w in dq.warnings:
        print(f"  - {w}")
    if dq.errors:
        print(f"ERRORS: {dq.errors}")

    # Chart construction + HTML export must not raise.
    figures = {
        "yang_zhang": make_yang_zhang_chart(vol.get("yang_zhang", pd.DataFrame())),
        "rv_spread": make_rv_spread_chart(vol.get("spread"), vol.get("stock_rv"),
                                          vol.get("index_rv"), result.benchmark.ticker),
        "income": make_income_statement_chart(inc, meta.currency or ""),
        "balance": make_balance_sheet_chart(bs),
    }
    for h, dist in result.return_distributions.items():
        figures[f"dist_{h}"] = make_return_distribution_chart(
            dist["returns"], h, dist["fit"], dist["grid"])
    path = report_export.export_html(result, figures, Path(__file__).resolve().parent.parent / "outputs")
    csv_bytes = report_export.export_processed_csv(result)
    print(f"HTML report: {path.name} ({path.stat().st_size / 1024:.0f} KB); "
          f"CSV zip: {len(csv_bytes) / 1024:.0f} KB")
    return True


if __name__ == "__main__":
    tickers = sys.argv[1:] or DEFAULT_TICKERS
    results = {t: check(t) for t in tickers}
    print(f"\n{'=' * 70}\nSummary: {results}")
    sys.exit(0 if all(results.values()) else 1)
