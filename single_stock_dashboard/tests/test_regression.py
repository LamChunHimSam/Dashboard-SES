import numpy as np
import pandas as pd
import pytest

from src.analytics.regression import (
    align_stock_index_returns,
    calculate_vol_decomposition,
    run_market_model,
)
from src.analytics.volatility import calculate_rolling_realized_vol, calculate_rv_spread


@pytest.fixture
def factor_returns():
    """Stock returns generated from a known market model (beta=1.5)."""
    rng = np.random.default_rng(7)
    n = 500
    dates = pd.bdate_range("2023-06-01", periods=n)
    index = pd.Series(rng.normal(0.0002, 0.010, n), index=dates)
    noise = pd.Series(rng.normal(0, 0.008, n), index=dates)
    stock = 0.0001 + 1.5 * index + noise
    return stock, index


def test_alignment_inner_joins_and_drops_na():
    a = pd.Series([0.01, 0.02, np.nan], index=pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03"]))
    b = pd.Series([0.005, 0.01], index=pd.to_datetime(["2024-01-02", "2024-01-03"]))
    aligned = align_stock_index_returns(a, b)
    assert len(aligned) == 1
    assert aligned.index[0] == pd.Timestamp("2024-01-02")
    assert list(aligned.columns) == ["stock", "index"]


def test_regression_recovers_beta(factor_returns):
    stock, index = factor_returns
    aligned = align_stock_index_returns(stock, index)
    result = run_market_model(aligned, lookback=500, min_observations=126)
    assert result is not None
    assert result.beta == pytest.approx(1.5, abs=0.15)
    assert 0.5 < result.r_squared < 0.95


def test_regression_insufficient_data_returns_none(factor_returns):
    stock, index = factor_returns
    aligned = align_stock_index_returns(stock.head(100), index.head(100))
    assert run_market_model(aligned, min_observations=126) is None


def test_vol_decomposition_variances_reconcile(factor_returns):
    stock, index = factor_returns
    aligned = align_stock_index_returns(stock, index)
    reg = run_market_model(aligned, lookback=500)
    decomp = calculate_vol_decomposition(reg)
    # sigma_stock^2 ~ systematic^2 + idiosyncratic^2 (PRD 8.5)
    reconstructed = np.sqrt(decomp.systematic_vol**2 + decomp.idiosyncratic_vol**2)
    assert reconstructed == pytest.approx(decomp.stock_vol_annual, rel=0.02)
    assert decomp.systematic_vol == pytest.approx(abs(reg.beta) * reg.index_vol_annual)


def test_negative_beta_gives_positive_systematic_vol(factor_returns):
    stock, index = factor_returns
    aligned = align_stock_index_returns(-stock, index)  # invert to force beta < 0
    reg = run_market_model(aligned, lookback=500)
    decomp = calculate_vol_decomposition(reg)
    assert reg.beta < 0
    assert decomp.systematic_vol > 0


def test_realized_vol_annualization():
    rng = np.random.default_rng(11)
    returns = pd.Series(rng.normal(0, 0.01, 300))
    rv = calculate_rolling_realized_vol(returns, window=30).dropna()
    # Daily sigma 1% -> annualized ~ 15.9%
    assert rv.mean() == pytest.approx(0.01 * np.sqrt(252), rel=0.1)


def test_rv_spread_alignment():
    idx_a = pd.bdate_range("2024-01-01", periods=10)
    idx_b = idx_a[2:]
    a = pd.Series(np.linspace(0.2, 0.3, 10), index=idx_a)
    b = pd.Series(np.full(8, 0.15), index=idx_b)
    spread = calculate_rv_spread(a, b)
    assert len(spread) == 8
    assert spread.iloc[-1] == pytest.approx(0.3 - 0.15)
