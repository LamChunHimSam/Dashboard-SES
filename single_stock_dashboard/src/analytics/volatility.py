"""30-day realized volatility and stock-minus-index spread (PRD 8.4)."""
from __future__ import annotations

import numpy as np
import pandas as pd


def calculate_rolling_realized_vol(
    returns: pd.Series,
    window: int = 30,
    annualization_days: int = 252,
) -> pd.Series:
    """Annualized close-to-close realized volatility over a rolling window.

    ``returns`` should be daily log returns (conventional and stable for
    volatility aggregation; the dashboard labels the output simply as
    annualized 30-day realized volatility).
    """
    vol = returns.rolling(window).std(ddof=1) * np.sqrt(annualization_days)
    vol.name = f"rv_{window}d"
    return vol


def calculate_rv_spread(stock_rv: pd.Series, index_rv: pd.Series) -> pd.Series:
    """Stock RV minus index RV on the intersection of dates."""
    aligned = pd.concat([stock_rv, index_rv], axis=1, join="inner")
    spread = aligned.iloc[:, 0] - aligned.iloc[:, 1]
    spread.name = "rv_spread"
    return spread


def select_vol_spikes(
    vol: pd.Series,
    change_window: int = 3,
    n: int = 3,
    min_separation: int = 5,
) -> pd.DataFrame:
    """Largest absolute changes in a vol series over ``change_window`` days.

    Ranks |vol(t) - vol(t - change_window)| and greedily keeps the top ``n``
    dates that are at least ``min_separation`` trading days apart, so one
    spike episode is not reported three times. Output is sorted newest first
    with columns: vol_before, vol_after, change.
    """
    clean = vol.dropna()
    change = (clean - clean.shift(change_window)).dropna()
    change = change[change != 0]  # a zero change is never a spike
    if change.empty:
        return pd.DataFrame(columns=["vol_before", "vol_after", "change"])

    # Separation is measured in actual trading days on the full series, not
    # on the filtered change index.
    positions = {date: i for i, date in enumerate(clean.index)}
    picked = []
    for date in change.abs().sort_values(ascending=False).index:
        if all(abs(positions[date] - positions[p]) >= min_separation for p in picked):
            picked.append(date)
        if len(picked) == n:
            break

    picked.sort(reverse=True)  # newest first
    return pd.DataFrame({
        "vol_before": [clean.shift(change_window)[d] for d in picked],
        "vol_after": [clean[d] for d in picked],
        "change": [change[d] for d in picked],
    }, index=pd.DatetimeIndex(picked, name="date"))
