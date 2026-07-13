"""Return calculations (PRD 8.1).

User-facing distributions use simple percentage returns; log returns are used
only internally for volatility aggregation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src.validation.schemas import StudentTFit


def calculate_simple_returns(prices: pd.Series, horizon: int = 1) -> pd.Series:
    """R_{t,h} = P_t / P_{t-h} - 1, with overlapping observations."""
    if horizon < 1:
        raise ValueError("horizon must be >= 1")
    return prices / prices.shift(horizon) - 1


def calculate_log_returns(prices: pd.Series) -> pd.Series:
    """Daily log returns (internal use only, e.g. 30d realized vol)."""
    return np.log(prices / prices.shift(1))


def fit_student_t(returns: pd.Series, min_obs: int = 100) -> StudentTFit:
    """Maximum-likelihood Student-t fit (df, loc, scale) with guardrails.

    No winsorization and no removal of extreme observations (PRD 8.3).
    """
    clean = returns.dropna()
    n = len(clean)
    if n < min_obs:
        return StudentTFit(df=np.nan, loc=np.nan, scale=np.nan, n_obs=n,
                           success=False,
                           message=f"Only {n} observations (minimum {min_obs}).")
    try:
        df, loc, scale = stats.t.fit(clean.values)
        if not np.isfinite([df, loc, scale]).all() or scale <= 0 or df <= 0:
            raise ValueError("non-finite or invalid fit parameters")
        return StudentTFit(df=float(df), loc=float(loc), scale=float(scale), n_obs=n)
    except Exception as exc:
        return StudentTFit(df=np.nan, loc=np.nan, scale=np.nan, n_obs=n,
                           success=False, message=f"Student-t fit failed: {exc}")


def build_distribution_grid(returns: pd.Series, fit: StudentTFit, points: int = 400) -> pd.DataFrame:
    """Evaluate the fitted t-density over the observed return range."""
    clean = returns.dropna()
    if clean.empty or not fit.success:
        return pd.DataFrame(columns=["x", "density"])
    lo, hi = clean.min(), clean.max()
    pad = 0.1 * (hi - lo) if hi > lo else 0.01
    x = np.linspace(lo - pad, hi + pad, points)
    density = stats.t.pdf(x, fit.df, loc=fit.loc, scale=fit.scale)
    return pd.DataFrame({"x": x, "density": density})
