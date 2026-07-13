"""Shared synthetic fixtures. Tests never hit the network."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def ohlc_prices() -> pd.DataFrame:
    """~2 years of synthetic geometric-random-walk OHLC data (seeded)."""
    rng = np.random.default_rng(42)
    n = 520
    dates = pd.bdate_range("2023-01-02", periods=n)
    log_ret = rng.normal(0.0003, 0.015, n)
    close = 100 * np.exp(np.cumsum(log_ret))
    open_ = close * np.exp(rng.normal(0, 0.004, n))
    high = np.maximum(open_, close) * np.exp(np.abs(rng.normal(0, 0.006, n)))
    low = np.minimum(open_, close) * np.exp(-np.abs(rng.normal(0, 0.006, n)))
    return pd.DataFrame(
        {"Open": open_, "High": high, "Low": low, "Close": close,
         "Volume": rng.integers(1e5, 1e7, n)},
        index=dates,
    )


@pytest.fixture
def quarterly_income() -> pd.DataFrame:
    """Synthetic quarterly income statement in yfinance layout (rows=items,
    columns=period end dates, newest first). The newest quarter has missing
    revenue to exercise the revenue-anchored selection rule."""
    cols = pd.to_datetime(["2025-03-31", "2024-12-31", "2024-09-30", "2024-06-30", "2024-03-31", "2023-12-31"])
    data = {
        "Total Revenue":  [np.nan, 120.0, 110.0, 105.0, 100.0, 95.0],
        "EBITDA":         [np.nan, 30.0, np.nan, 26.0, 25.0, 24.0],
        "Net Income":     [np.nan, 15.0, 13.0, -2.0, 12.0, 11.0],
    }
    return pd.DataFrame(data, index=cols).T


@pytest.fixture
def quarterly_balance() -> pd.DataFrame:
    cols = pd.to_datetime(["2025-03-31", "2024-12-31"])
    data = {
        "Total Assets":                              [1000.0, 950.0],
        "Current Assets":                            [400.0, 380.0],
        "Current Liabilities":                       [250.0, 240.0],
        "Total Liabilities Net Minority Interest":   [600.0, 570.0],
        "Stockholders Equity":                       [400.0, 380.0],
    }
    return pd.DataFrame(data, index=cols).T


@pytest.fixture
def quarterly_cashflow() -> pd.DataFrame:
    cols = pd.to_datetime(["2025-03-31", "2024-12-31", "2024-09-30", "2024-06-30"])
    data = {
        "Operating Cash Flow":  [50.0, 55.0, 48.0, 52.0],
        "Capital Expenditure":  [-10.0, -12.0, -9.0, np.nan],
        "Free Cash Flow":       [np.nan, 43.0, np.nan, np.nan],
    }
    return pd.DataFrame(data, index=cols).T
