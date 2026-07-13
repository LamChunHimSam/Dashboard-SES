import numpy as np
import pandas as pd
import pytest

from src.analytics.yang_zhang import calculate_rolling_yang_zhang


def reference_yang_zhang(ohlc: pd.DataFrame, window: int, ann: int = 252) -> pd.Series:
    """Separately coded loop-based reference implementation (PRD 8.2 validation)."""
    data = ohlc[["Open", "High", "Low", "Close"]].dropna()
    prev_close = data["Close"].shift(1)
    o = np.log(data["Open"] / prev_close)
    c = np.log(data["Close"] / data["Open"])
    u = np.log(data["High"] / data["Open"])
    d = np.log(data["Low"] / data["Open"])
    rs = u * (u - c) + d * (d - c)

    k = 0.34 / (1.34 + (window + 1) / (window - 1))
    out = pd.Series(np.nan, index=data.index)
    for i in range(len(data)):
        if i + 1 < window + 1:  # need `window` rows each with a previous close
            continue
        sl = slice(i - window + 1, i + 1)
        var_o = o.iloc[sl].var(ddof=1)
        var_c = c.iloc[sl].var(ddof=1)
        mean_rs = rs.iloc[sl].mean()
        out.iloc[i] = np.sqrt(ann * (var_o + k * var_c + (1 - k) * mean_rs))
    return out


def test_matches_reference_implementation(ohlc_prices):
    fast = calculate_rolling_yang_zhang(ohlc_prices, 21)
    slow = reference_yang_zhang(ohlc_prices, 21)
    both = pd.concat([fast, slow], axis=1).dropna()
    assert len(both) > 400
    np.testing.assert_allclose(both.iloc[:, 0], both.iloc[:, 1], rtol=1e-10)


def test_constant_prices_give_zero_vol():
    n = 100
    dates = pd.bdate_range("2024-01-01", periods=n)
    flat = pd.DataFrame({"Open": 50.0, "High": 50.0, "Low": 50.0, "Close": 50.0}, index=dates)
    vol = calculate_rolling_yang_zhang(flat, 21)
    assert (vol.dropna() == 0).all()


def test_window_unavailable_until_sufficient_observations(ohlc_prices):
    vol = calculate_rolling_yang_zhang(ohlc_prices, 63)
    # First valid value needs 63 windowed rows plus one prior close.
    assert vol.iloc[:63].isna().all()
    assert vol.iloc[63:].notna().all()


def test_missing_opens_are_dropped_not_filled(ohlc_prices):
    damaged = ohlc_prices.copy()
    damaged.loc[damaged.index[100:110], "Open"] = np.nan
    vol = calculate_rolling_yang_zhang(damaged, 21)
    # Rows with missing opens are removed entirely: no output on those dates.
    assert not vol.index.isin(damaged.index[100:110]).any()
    assert vol.notna().sum() > 0


def test_insufficient_data_returns_empty():
    one_row = pd.DataFrame({"Open": [1.0], "High": [1.0], "Low": [1.0], "Close": [1.0]})
    assert calculate_rolling_yang_zhang(one_row, 21).empty


def test_annualization_scaling(ohlc_prices):
    daily = calculate_rolling_yang_zhang(ohlc_prices, 21, annualization_days=1)
    annual = calculate_rolling_yang_zhang(ohlc_prices, 21, annualization_days=252)
    both = pd.concat([daily, annual], axis=1).dropna()
    np.testing.assert_allclose(both.iloc[:, 1], both.iloc[:, 0] * np.sqrt(252), rtol=1e-12)


def test_level_is_plausible(ohlc_prices):
    # Synthetic data has ~1.5% daily vol => ~24% annualized; YZ should be near that.
    vol = calculate_rolling_yang_zhang(ohlc_prices, 252).dropna()
    assert 0.15 < vol.iloc[-1] < 0.40
