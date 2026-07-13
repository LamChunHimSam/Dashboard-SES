"""Rolling annualized Yang-Zhang volatility (PRD 8.2).

Estimator (Yang & Zhang, 2000), per rolling window of n daily observations:

    o_t = ln(Open_t / Close_{t-1})        overnight return
    c_t = ln(Close_t / Open_t)            open-to-close return
    u_t = ln(High_t / Open_t)
    d_t = ln(Low_t / Open_t)

    sigma_o^2  = sample variance of o_t                (ddof = 1)
    sigma_c^2  = sample variance of c_t                (ddof = 1)
    sigma_rs^2 = mean of u_t (u_t - c_t) + d_t (d_t - c_t)   (Rogers-Satchell)

    k = 0.34 / (1.34 + (n + 1) / (n - 1))
    sigma_YZ^2 = sigma_o^2 + k sigma_c^2 + (1 - k) sigma_rs^2

Annualized as sqrt(252 * sigma_YZ^2).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def calculate_rolling_yang_zhang(
    ohlc: pd.DataFrame,
    window: int,
    annualization_days: int = 252,
) -> pd.Series:
    """Rolling annualized Yang-Zhang volatility.

    Rows missing any required OHLC input are removed before computation
    (never forward-filled). A window is NaN until it has `window` complete
    observations, each with a valid previous close.
    """
    required = ["Open", "High", "Low", "Close"]
    data = ohlc[required].dropna()
    if len(data) < 2:
        return pd.Series(dtype=float, name=f"yz_{window}d")

    prev_close = data["Close"].shift(1)
    o = np.log(data["Open"] / prev_close)
    c = np.log(data["Close"] / data["Open"])
    u = np.log(data["High"] / data["Open"])
    d = np.log(data["Low"] / data["Open"])
    rs = u * (u - c) + d * (d - c)

    n = window
    k = 0.34 / (1.34 + (n + 1) / (n - 1))

    var_o = o.rolling(n).var(ddof=1)
    var_c = c.rolling(n).var(ddof=1)
    mean_rs = rs.rolling(n).mean()

    variance = var_o + k * var_c + (1 - k) * mean_rs
    # Numerical noise can push a near-zero variance slightly negative.
    variance = variance.clip(lower=0)
    vol = np.sqrt(annualization_days * variance)
    vol.name = f"yz_{window}d"
    return vol
