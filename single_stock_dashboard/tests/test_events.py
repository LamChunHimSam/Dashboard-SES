import numpy as np
import pandas as pd
import pytest

from src.analytics.drawdowns import (
    build_event_table,
    calculate_rolling_return_zscore,
    select_recent_extreme_events,
)


def _returns_with_crashes():
    rng = np.random.default_rng(21)
    n = 600
    dates = pd.bdate_range("2023-01-02", periods=n)
    returns = pd.Series(rng.normal(0.0005, 0.01, n), index=dates)
    crash_days = [dates[300], dates[400], dates[450], dates[500]]
    returns[crash_days] = -0.08  # ~ -8 sigma events
    return returns, crash_days


def test_zscore_excludes_event_from_own_benchmark():
    returns, crash_days = _returns_with_crashes()
    z = calculate_rolling_return_zscore(returns, window=252, min_periods=126)
    # If the event day were included in its own mean/std the z would shrink;
    # with the shift it must be far below -3.
    assert z[crash_days[1]] < -5


def test_zscore_shift_by_one_day():
    returns, _ = _returns_with_crashes()
    z = calculate_rolling_return_zscore(returns, window=252, min_periods=126)
    # Manually verify one date: benchmark stats end the day before.
    t = returns.index[350]
    window = returns.loc[: returns.index[349]].tail(252)
    expected = (returns[t] - window.mean()) / window.std(ddof=1)
    assert z[t] == pytest.approx(expected)


def test_selects_three_most_recent_events():
    returns, crash_days = _returns_with_crashes()
    z = calculate_rolling_return_zscore(returns, window=252, min_periods=126)
    frame = pd.DataFrame({"zscore": z, "daily_return": returns}).dropna()
    events = select_recent_extreme_events(frame, threshold=3.0, n=3)
    assert len(events) == 3
    # Newest first, and the oldest crash (index 300) is excluded.
    assert list(events.index) == [crash_days[3], crash_days[2], crash_days[1]]


def test_positive_moves_also_qualify():
    dates = pd.bdate_range("2024-01-01", periods=5)
    frame = pd.DataFrame({"zscore": [4.2, -1.0, 0.5, -3.5, 1.0],
                          "daily_return": [0.08, -0.01, 0.0, -0.04, 0.01]}, index=dates)
    events = select_recent_extreme_events(frame, threshold=3.0, n=3)
    assert len(events) == 2  # the +4.2 and the -3.5 both qualify
    assert events["zscore"].iloc[-1] == 4.2  # positive event included


def test_fewer_events_than_requested():
    dates = pd.bdate_range("2024-01-01", periods=5)
    frame = pd.DataFrame({"zscore": [-4.0, -1.0, 0.5, -3.5, 1.0],
                          "daily_return": [-0.05, -0.01, 0.0, -0.04, 0.01]}, index=dates)
    events = select_recent_extreme_events(frame, threshold=3.0, n=3)
    assert len(events) == 2


def test_no_events_returns_empty():
    dates = pd.bdate_range("2024-01-01", periods=3)
    frame = pd.DataFrame({"zscore": [0.1, -0.5, 1.0], "daily_return": [0.0, 0.0, 0.0]}, index=dates)
    assert select_recent_extreme_events(frame).empty


def test_event_table_columns(ohlc_prices):
    close = ohlc_prices["Close"].copy()
    # Inject a crash by scaling all prices after the crash date.
    crash_date = close.index[400]
    factor = pd.Series(1.0, index=close.index)
    factor.loc[crash_date:] = 0.90
    prices = ohlc_prices.copy()
    for col in ["Open", "High", "Low", "Close"]:
        prices[col] = prices[col] * factor
    daily = prices["Close"] / prices["Close"].shift(1) - 1
    z = calculate_rolling_return_zscore(daily, 252, 126)
    yz21 = pd.Series(0.25, index=prices.index)
    table = build_event_table(prices, daily, z, yz21)
    assert set(table.columns) == {"daily_return", "zscore", "open_to_close", "overnight_gap", "yz_21d"}
    assert len(table) <= 3
    if not table.empty:
        assert (table["zscore"].abs() >= 3.0).all()
