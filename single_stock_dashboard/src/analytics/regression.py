"""Single-factor market model and volatility decomposition (PRD 8.5)."""
from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.validation.schemas import RegressionResult, VolDecomposition


def align_stock_index_returns(stock: pd.Series, index: pd.Series) -> pd.DataFrame:
    """Inner-join daily returns on date and drop incomplete rows."""
    aligned = pd.concat([stock.rename("stock"), index.rename("index")], axis=1, join="inner")
    return aligned.dropna()


def run_market_model(
    aligned_returns: pd.DataFrame,
    lookback: int = 252,
    min_observations: int = 126,
    annualization_days: int = 252,
) -> Optional[RegressionResult]:
    """OLS of stock returns on index returns over the trailing lookback.

    Returns None when fewer than ``min_observations`` aligned rows exist.
    """
    data = aligned_returns.tail(lookback)
    if len(data) < min_observations:
        return None

    y = data["stock"].values
    x = sm.add_constant(data["index"].values)
    model = sm.OLS(y, x).fit()

    ann = np.sqrt(annualization_days)
    return RegressionResult(
        alpha=float(model.params[0]),
        beta=float(model.params[1]),
        r_squared=float(model.rsquared),
        residual_std_daily=float(np.std(model.resid, ddof=2)),
        n_obs=len(data),
        stock_vol_annual=float(data["stock"].std(ddof=1) * ann),
        index_vol_annual=float(data["index"].std(ddof=1) * ann),
    )


def calculate_vol_decomposition(
    result: RegressionResult,
    annualization_days: int = 252,
) -> VolDecomposition:
    """Systematic = |beta| * sigma_index; idiosyncratic = residual std * sqrt(252).

    Variances reconcile approximately (sigma_stock^2 ~ sys^2 + idio^2);
    the two components must never be added linearly (PRD 8.5).
    """
    systematic = abs(result.beta) * result.index_vol_annual
    idiosyncratic = result.residual_std_daily * np.sqrt(annualization_days)
    return VolDecomposition(
        beta=result.beta,
        r_squared=result.r_squared,
        stock_vol_annual=result.stock_vol_annual,
        index_vol_annual=result.index_vol_annual,
        systematic_vol=float(systematic),
        idiosyncratic_vol=float(idiosyncratic),
        n_obs=result.n_obs,
    )
