"""Option-chain retrieval for comparable-company ATM implied-vol term
structures. Retrieval plus a small pure ATM-extraction helper (unit-tested).

Data source is Yahoo's retail option chains via yfinance: quotes can be
stale and the IVs are Yahoo's own calculation — good enough for a first-pass
level check against comps, not a pricing input.
"""
from __future__ import annotations

import re
from typing import Optional

import numpy as np
import pandas as pd
import yfinance as yf

TICKER_RE = re.compile(r"^[A-Z0-9][A-Z0-9.\-^]{0,11}$")


def sanitize_comp_ticker(raw: str) -> Optional[str]:
    """Validate an AI-supplied ticker before it is used in a data request."""
    if not isinstance(raw, str):
        return None
    candidate = raw.strip().upper()
    return candidate if TICKER_RE.match(candidate) else None


def atm_iv_from_chain(calls: pd.DataFrame, puts: pd.DataFrame, spot: float,
                      band: float = 0.05) -> Optional[float]:
    """Median implied vol of near-the-money contracts (pure function).

    Uses calls and puts with strikes within ``band`` of spot, discarding
    junk IVs (<= 1% or > 500%). Returns None when nothing usable remains.
    """
    ivs = []
    for chain in (calls, puts):
        if chain is None or chain.empty or "impliedVolatility" not in chain.columns:
            continue
        near = chain[(chain["strike"] >= spot * (1 - band)) &
                     (chain["strike"] <= spot * (1 + band))]
        iv = near["impliedVolatility"].dropna()
        ivs.extend(iv[(iv > 0.01) & (iv <= 5.0)].tolist())
    return float(np.median(ivs)) if ivs else None


def get_iv_term_structure(ticker: str, max_expiries: int = 8,
                          max_days: int = 400) -> pd.DataFrame:
    """ATM implied vol per listed expiry for one ticker.

    Returns a DataFrame with columns [expiry, days, atm_iv], empty when the
    ticker has no usable listed options. Never raises.
    """
    empty = pd.DataFrame(columns=["expiry", "days", "atm_iv"])
    try:
        t = yf.Ticker(ticker)
        spot = None
        try:
            spot = t.info.get("currentPrice") or t.info.get("regularMarketPrice")
        except Exception:
            pass
        if not spot:
            hist = t.history(period="5d")
            if hist is None or hist.empty:
                return empty
            spot = float(hist["Close"].iloc[-1])
        spot = float(spot)

        expiries = t.options or ()
        today = pd.Timestamp.today().normalize()
        rows = []
        for exp in expiries:
            days = (pd.Timestamp(exp) - today).days
            if days < 5:          # skip same-week expiries (noisy IVs)
                continue
            if days > max_days:
                break
            chain = t.option_chain(exp)
            iv = atm_iv_from_chain(chain.calls, chain.puts, spot)
            if iv is not None:
                rows.append({"expiry": pd.Timestamp(exp), "days": days, "atm_iv": iv})
            if len(rows) >= max_expiries:
                break
        return pd.DataFrame(rows) if rows else empty
    except Exception:
        return empty
