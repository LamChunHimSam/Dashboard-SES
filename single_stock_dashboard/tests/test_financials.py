import numpy as np
import pandas as pd
import pytest

from src.analytics.financials import (
    build_cash_flow_view,
    build_income_statement_view,
    format_period_label,
    normalize_statement_index,
    select_four_revenue_valid_periods,
    select_operating_metric,
)


def test_four_period_selection_skips_missing_revenue(quarterly_income):
    normalized = normalize_statement_index(quarterly_income)
    periods, label = select_four_revenue_valid_periods(normalized)
    assert label == "Total Revenue"
    # Newest quarter (2025-03-31) has NaN revenue and must be skipped.
    assert pd.Timestamp("2025-03-31") not in periods
    assert len(periods) == 4
    # Chronological, oldest -> newest.
    assert periods == sorted(periods)
    assert periods[-1] == pd.Timestamp("2024-12-31")


def test_fewer_than_four_valid_periods():
    cols = pd.to_datetime(["2025-03-31", "2024-12-31"])
    stmt = pd.DataFrame({"Total Revenue": [100.0, 90.0]}, index=cols).T
    periods, _ = select_four_revenue_valid_periods(normalize_statement_index(stmt))
    assert len(periods) == 2


def test_no_revenue_row_returns_empty():
    cols = pd.to_datetime(["2025-03-31"])
    stmt = pd.DataFrame({"Gross Profit": [50.0]}, index=cols).T
    periods, label = select_four_revenue_valid_periods(normalize_statement_index(stmt))
    assert periods == [] and label is None


def test_operating_metric_priority_prefers_ebitda(quarterly_income):
    metric = select_operating_metric(normalize_statement_index(quarterly_income))
    assert metric.label == "EBITDA"


def test_operating_metric_falls_back_when_ebitda_missing():
    cols = pd.to_datetime(["2025-03-31"])
    stmt = pd.DataFrame({"Total Revenue": [100.0], "Operating Income": [20.0]}, index=cols).T
    metric = select_operating_metric(normalize_statement_index(stmt))
    assert metric.label == "Operating Income"
    assert metric.display_name == "Operating Income"  # never labelled EBITDA


def test_operating_metric_skips_all_nan_row():
    cols = pd.to_datetime(["2025-03-31"])
    stmt = pd.DataFrame({"EBITDA": [np.nan], "EBIT": [15.0]}, index=cols).T
    metric = select_operating_metric(normalize_statement_index(stmt))
    assert metric.label == "EBIT"


def test_income_view_margin_and_gaps(quarterly_income):
    view = build_income_statement_view(quarterly_income)
    frame = view["view"]
    assert len(frame) == 4
    # 2024-09-30 has EBITDA NaN: must stay NaN (gap), never zero.
    assert np.isnan(frame.loc[pd.Timestamp("2024-09-30"), "operating"])
    # Margin = NI / revenue.
    assert frame.loc[pd.Timestamp("2024-12-31"), "margin"] == pytest.approx(15 / 120)
    # Negative net income must remain negative.
    assert frame.loc[pd.Timestamp("2024-06-30"), "net_income"] == -2.0


def test_income_view_margin_unavailable_when_revenue_zero():
    cols = pd.to_datetime(["2025-03-31", "2024-12-31"])
    stmt = pd.DataFrame({"Total Revenue": [0.0, 100.0], "Net Income": [5.0, 10.0]}, index=cols).T
    frame = build_income_statement_view(stmt)["view"]
    assert np.isnan(frame.loc[pd.Timestamp("2025-03-31"), "margin"])
    assert frame.loc[pd.Timestamp("2024-12-31"), "margin"] == pytest.approx(0.10)


def test_period_labels():
    assert format_period_label(pd.Timestamp("2025-03-31")) == "Q1 2025"
    assert format_period_label(pd.Timestamp("2024-12-31")) == "Q4 2024"
    assert format_period_label(pd.Timestamp("2024-12-31"), "annual") == "FY 2024"


def test_cash_flow_capex_sign_normalization(quarterly_cashflow):
    table, warnings = build_cash_flow_view(quarterly_cashflow)
    latest = table.columns[-1]  # newest period (2025-03-31)
    assert latest == pd.Timestamp("2025-03-31")
    # Capex reported as -10 -> displayed as +10 outflow; raw kept.
    assert table.loc["capex", latest] == pytest.approx(10.0)
    assert table.loc["capex_raw", latest] == pytest.approx(-10.0)
    # FCF not reported for the latest quarter -> calculated OCF - |capex|.
    assert table.loc["free_cash_flow", latest] == pytest.approx(40.0)
    # FCF reported for 2024-12-31 -> reported value used, not recalculated.
    assert table.loc["free_cash_flow", pd.Timestamp("2024-12-31")] == pytest.approx(43.0)
    assert any("calculated" in w.lower() for w in warnings)


def test_cash_flow_missing_capex_gives_nan_not_zero(quarterly_cashflow):
    table, _ = build_cash_flow_view(quarterly_cashflow)
    oldest = pd.Timestamp("2024-06-30")
    assert np.isnan(table.loc["capex", oldest])
    assert np.isnan(table.loc["free_cash_flow", oldest])


def test_cash_flow_empty_statement():
    table, warnings = build_cash_flow_view(pd.DataFrame())
    assert table.empty
    assert warnings
