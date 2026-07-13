import numpy as np
import pandas as pd
import pytest

from src.analytics.financials import build_balance_sheet_snapshot


def test_reconciliation_green(quarterly_balance):
    snap = build_balance_sheet_snapshot(quarterly_balance, currency="USD")
    assert snap.period == pd.Timestamp("2025-03-31")
    # Non-current assets derived: 1000 - 400 = 600.
    assert snap.non_current_assets == pytest.approx(600.0)
    # Non-current liabilities derived: 600 - 250 = 350.
    assert snap.non_current_liabilities == pytest.approx(350.0)
    # A* = 400 + 600 = 1000; L&E* = 250 + 350 + 400 = 1000 -> exact match.
    assert snap.difference == pytest.approx(0.0)
    assert snap.mismatch_pct == pytest.approx(0.0)
    assert snap.status == "green"
    assert any("derived" in d.lower() for d in snap.derivations)


def test_reconciliation_amber():
    cols = pd.to_datetime(["2025-03-31"])
    stmt = pd.DataFrame({
        "Total Assets": [1000.0],
        "Current Assets": [400.0],
        "Current Liabilities": [250.0],
        "Total Liabilities Net Minority Interest": [600.0],
        "Stockholders Equity": [370.0],  # A*=1000, L&E*=970 -> 3% mismatch
    }, index=cols).T
    snap = build_balance_sheet_snapshot(stmt)
    assert snap.mismatch_pct == pytest.approx(30 / 1000)
    assert snap.status == "amber"


def test_reconciliation_red():
    cols = pd.to_datetime(["2025-03-31"])
    stmt = pd.DataFrame({
        "Total Assets": [1000.0],
        "Current Assets": [400.0],
        "Current Liabilities": [250.0],
        "Total Liabilities Net Minority Interest": [600.0],
        "Stockholders Equity": [300.0],  # A*=1000, L&E*=900 -> 10% mismatch
    }, index=cols).T
    snap = build_balance_sheet_snapshot(stmt)
    assert snap.status == "red"
    assert any("mismatch" in w.lower() for w in snap.warnings)


def test_incomplete_components_do_not_force_reconciliation():
    cols = pd.to_datetime(["2025-03-31"])
    stmt = pd.DataFrame({
        "Total Assets": [1000.0],  # no current-asset or liability split
        "Stockholders Equity": [400.0],
    }, index=cols).T
    snap = build_balance_sheet_snapshot(stmt)
    assert snap.total_assets == pytest.approx(1000.0)
    assert snap.mismatch_pct is None
    assert snap.status == "unavailable"
    assert snap.warnings


def test_alias_fallback_for_equity():
    cols = pd.to_datetime(["2025-03-31"])
    stmt = pd.DataFrame({
        "Total Assets": [1000.0],
        "Total Current Assets": [400.0],   # secondary alias
        "Total Current Liabilities": [250.0],
        "Total Liabilities": [600.0],      # secondary alias
        "Common Stock Equity": [400.0],    # tertiary alias
    }, index=cols).T
    snap = build_balance_sheet_snapshot(stmt)
    assert snap.current_assets == pytest.approx(400.0)
    assert snap.equity == pytest.approx(400.0)
    assert snap.status == "green"


def test_empty_balance_sheet():
    snap = build_balance_sheet_snapshot(pd.DataFrame())
    assert snap.period is None
    assert snap.status == "unavailable"


def test_latest_period_skipped_if_unusable(quarterly_balance):
    damaged = quarterly_balance.copy()
    damaged.loc[:, pd.Timestamp("2025-03-31")] = np.nan
    snap = build_balance_sheet_snapshot(damaged)
    assert snap.period == pd.Timestamp("2024-12-31")
