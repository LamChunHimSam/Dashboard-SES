"""Data-quality checks for raw retrieved data (PRD section 13)."""
from __future__ import annotations

from typing import List

import pandas as pd

REQUIRED_OHLC = ["Open", "High", "Low", "Close"]


def check_price_history(df: pd.DataFrame, label: str = "stock") -> List[str]:
    """Validate an OHLC price frame; return a list of warning strings.

    An empty return value means all checks passed. Fatal problems (empty
    frame, missing columns) raise ValueError because nothing downstream can
    run without prices.
    """
    if df is None or df.empty:
        raise ValueError(f"No price history returned for {label}.")

    missing_cols = [c for c in REQUIRED_OHLC if c not in df.columns]
    if missing_cols:
        raise ValueError(f"{label}: price history missing columns {missing_cols}.")

    warnings: List[str] = []

    if not df.index.is_monotonic_increasing:
        warnings.append(f"{label}: dates are not monotonically increasing; sorted automatically.")
    if df.index.duplicated().any():
        n = int(df.index.duplicated().sum())
        warnings.append(f"{label}: {n} duplicate dates found; duplicates dropped.")

    ohlc = df[REQUIRED_OHLC]
    nonpositive = (ohlc <= 0).any(axis=1) & ohlc.notna().all(axis=1)
    if nonpositive.any():
        warnings.append(f"{label}: {int(nonpositive.sum())} rows with non-positive OHLC values.")

    complete = ohlc.notna().all(axis=1)
    high_bad = complete & (df["High"] < df[["Open", "Close", "Low"]].max(axis=1))
    low_bad = complete & (df["Low"] > df[["Open", "Close", "High"]].min(axis=1))
    if high_bad.any():
        warnings.append(f"{label}: {int(high_bad.sum())} rows where High < max(Open, Close, Low).")
    if low_bad.any():
        warnings.append(f"{label}: {int(low_bad.sum())} rows where Low > min(Open, Close, High).")

    return warnings


def clean_price_history(df: pd.DataFrame) -> pd.DataFrame:
    """Sort by date, drop duplicate dates, and drop rows missing any OHLC input."""
    df = df.sort_index()
    df = df[~df.index.duplicated(keep="last")]
    df = df.dropna(subset=[c for c in REQUIRED_OHLC if c in df.columns])
    return df


def check_overlap(stock: pd.DataFrame, benchmark: pd.DataFrame, min_obs: int = 126) -> List[str]:
    """Check the stock/benchmark date overlap is large enough for regression."""
    overlap = stock.index.intersection(benchmark.index)
    if len(overlap) < min_obs:
        return [
            f"Only {len(overlap)} overlapping trading days with the benchmark "
            f"(minimum {min_obs}); regression-based metrics may be unavailable."
        ]
    return []


def check_statement(df: pd.DataFrame, name: str) -> List[str]:
    """Basic sanity checks on a financial-statement frame."""
    warnings: List[str] = []
    if df is None or df.empty:
        return [f"{name}: statement is empty or unavailable."]
    try:
        pd.to_datetime(df.columns)
    except (ValueError, TypeError):
        warnings.append(f"{name}: period columns could not be parsed as dates.")
    if pd.Index(df.columns).duplicated().any():
        warnings.append(f"{name}: duplicate period columns present.")
    return warnings
