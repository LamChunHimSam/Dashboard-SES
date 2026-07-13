"""Large negative daily return events via rolling z-scores (PRD 8.6)."""
from __future__ import annotations

import numpy as np
import pandas as pd


def calculate_rolling_return_zscore(
    returns: pd.Series,
    window: int = 252,
    min_periods: int = 126,
) -> pd.Series:
    """z_t = (R_t - mu) / sigma with mu, sigma from the trailing window.

    The rolling mean and std are shifted by one day so the event itself is
    excluded from its own benchmark.
    """
    mu = returns.rolling(window, min_periods=min_periods).mean().shift(1)
    sigma = returns.rolling(window, min_periods=min_periods).std(ddof=1).shift(1)
    z = (returns - mu) / sigma
    z.name = "zscore"
    return z


def select_recent_extreme_events(
    data: pd.DataFrame,
    threshold: float = 3.0,
    n: int = 3,
) -> pd.DataFrame:
    """Most recent ``n`` rows where |zscore| >= threshold, newest first.

    Captures large moves in either direction (positive or negative).
    ``data`` must contain a ``zscore`` column; all other columns are carried
    through to the output.
    """
    qualifying = data[data["zscore"].abs() >= abs(threshold)]
    return qualifying.sort_index(ascending=False).head(n)


def build_event_table(
    prices: pd.DataFrame,
    daily_returns: pd.Series,
    zscores: pd.Series,
    yz_21d: pd.Series,
    threshold: float = 3.0,
    n: int = 3,
) -> pd.DataFrame:
    """Assemble the extreme-move display table (large moves either direction)."""
    open_to_close = prices["Close"] / prices["Open"] - 1
    overnight_gap = prices["Open"] / prices["Close"].shift(1) - 1

    frame = pd.DataFrame({
        "daily_return": daily_returns,
        "zscore": zscores,
        "open_to_close": open_to_close,
        "overnight_gap": overnight_gap,
        "yz_21d": yz_21d,
    }).dropna(subset=["daily_return", "zscore"])

    return select_recent_extreme_events(frame, threshold=threshold, n=n)
