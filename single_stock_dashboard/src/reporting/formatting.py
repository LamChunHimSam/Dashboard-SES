"""Number and date formatting helpers (PRD section 11)."""
from __future__ import annotations

from typing import Optional

import pandas as pd


def fmt_price(value: Optional[float], currency: str = "") -> str:
    if value is None or pd.isna(value):
        return "N/A"
    decimals = 4 if abs(value) < 1 else 2
    prefix = f"{currency} " if currency else ""
    return f"{prefix}{value:,.{decimals}f}"


def fmt_compact(value: Optional[float], currency: str = "") -> str:
    """Compact notation for market cap and statement values (e.g. 2.95T)."""
    if value is None or pd.isna(value):
        return "N/A"
    prefix = f"{currency} " if currency else ""
    abs_v = abs(value)
    for threshold, suffix in [(1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")]:
        if abs_v >= threshold:
            return f"{prefix}{value / threshold:,.2f}{suffix}"
    return f"{prefix}{value:,.0f}"


def fmt_vol(value: Optional[float]) -> str:
    """Volatility as a percentage with 1 decimal place."""
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value * 100:.1f}%"


def fmt_return(value: Optional[float]) -> str:
    """Return as a percentage with 2 decimal places."""
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value * 100:+.2f}%"


def fmt_ratio(value: Optional[float]) -> str:
    """Beta, R-squared, z-scores: 2 decimal places."""
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:.2f}"


def fmt_date(value) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return pd.Timestamp(value).strftime("%d %b %Y")
