"""Price history and company metadata retrieval. Retrieval only - no analytics."""
from __future__ import annotations

from typing import Optional

import pandas as pd
import yfinance as yf

from src.validation.schemas import Metadata, to_float

# Displayed metric -> yfinance info field. Both names are kept on Metadata.raw_fields
# so the data-quality panel can show exactly which raw field fed each metric.
INFO_FIELD_MAP = {
    "name": "longName",
    "exchange": "exchange",
    "quote_type": "quoteType",
    "currency": "currency",
    "country": "country",
    "current_price": "currentPrice",
    "market_cap": "marketCap",
    "trailing_pe": "trailingPE",
    "forward_pe": "forwardPE",
    "beta": "beta",
    "week52_low": "fiftyTwoWeekLow",
    "week52_high": "fiftyTwoWeekHigh",
    "sector": "sector",
    "industry": "industry",
}

NUMERIC_FIELDS = {
    "current_price", "market_cap", "trailing_pe", "forward_pe",
    "beta", "week52_low", "week52_high",
}

# Fallback fields tried when the primary info field is missing.
INFO_FALLBACKS = {
    "name": ["shortName"],
    "current_price": ["regularMarketPrice", "previousClose"],
}


def get_price_history(ticker: str, period: str = "10y") -> pd.DataFrame:
    """Retrieve daily OHLCV history with corporate-action adjustment.

    Uses ``auto_adjust=True`` so Open/High/Low/Close are all consistently
    adjusted (PRD 6.1): adjusted close is never mixed with unadjusted OHL.
    """
    df = yf.Ticker(ticker).history(period=period, interval="1d", auto_adjust=True)
    if df is None or df.empty:
        return pd.DataFrame()
    # Normalize the index to timezone-naive dates for clean alignment.
    df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
    return df


def get_ticker_metadata(ticker: str) -> Metadata:
    """Retrieve company information; missing fields stay None (rendered N/A).

    Missing numeric values are never substituted (no zero P/E, no inferred
    market cap) per PRD 6.2.
    """
    try:
        info = yf.Ticker(ticker).info or {}
    except Exception:
        info = {}

    meta = Metadata(ticker=ticker)
    for attr, field in INFO_FIELD_MAP.items():
        value = info.get(field)
        source = field
        if value is None:
            for fallback in INFO_FALLBACKS.get(attr, []):
                value = info.get(fallback)
                if value is not None:
                    source = fallback
                    break
        if attr in NUMERIC_FIELDS:
            value = to_float(value)
        if value is not None:
            setattr(meta, attr, value)
            meta.raw_fields[attr] = source
    return meta
