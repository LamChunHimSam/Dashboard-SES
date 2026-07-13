import numpy as np
import pandas as pd
import pytest

from src.analytics.returns import (
    build_distribution_grid,
    calculate_log_returns,
    calculate_simple_returns,
    fit_student_t,
)


def test_simple_return_one_day():
    prices = pd.Series([100.0, 110.0, 99.0])
    returns = calculate_simple_returns(prices, 1)
    assert np.isnan(returns.iloc[0])
    assert returns.iloc[1] == pytest.approx(0.10)
    assert returns.iloc[2] == pytest.approx(-0.10)


def test_simple_return_multi_horizon():
    prices = pd.Series([100.0, 105.0, 110.0, 120.0, 90.0])
    returns = calculate_simple_returns(prices, 3)
    # P_t / P_{t-3} - 1: index 3 -> 120/100 - 1
    assert returns.iloc[3] == pytest.approx(0.20)
    assert returns.iloc[4] == pytest.approx(90 / 105 - 1)
    assert returns.iloc[:3].isna().all()


def test_simple_returns_are_overlapping():
    prices = pd.Series(np.linspace(100, 120, 30))
    returns = calculate_simple_returns(prices, 5).dropna()
    assert len(returns) == 25  # every day, not every 5th day


def test_invalid_horizon_raises():
    with pytest.raises(ValueError):
        calculate_simple_returns(pd.Series([1.0, 2.0]), 0)


def test_log_returns_match_definition():
    prices = pd.Series([100.0, 110.0])
    assert calculate_log_returns(prices).iloc[1] == pytest.approx(np.log(1.1))


def test_student_t_fit_recovers_parameters():
    rng = np.random.default_rng(0)
    sample = pd.Series(rng.standard_t(df=5, size=20000) * 0.02)
    fit = fit_student_t(sample)
    assert fit.success
    assert fit.df == pytest.approx(5, rel=0.35)
    assert fit.scale == pytest.approx(0.02, rel=0.1)
    assert fit.loc == pytest.approx(0.0, abs=0.002)


def test_student_t_fit_insufficient_observations():
    fit = fit_student_t(pd.Series(np.random.default_rng(1).normal(size=50)), min_obs=100)
    assert not fit.success
    assert "50" in fit.message


def test_distribution_grid_integrates_to_one():
    rng = np.random.default_rng(2)
    sample = pd.Series(rng.standard_t(df=6, size=5000) * 0.02)
    fit = fit_student_t(sample)
    grid = build_distribution_grid(sample, fit)
    integral = np.trapezoid(grid["density"], grid["x"])
    assert integral == pytest.approx(1.0, abs=0.05)


def test_distribution_grid_empty_on_failed_fit():
    sample = pd.Series(np.random.default_rng(3).normal(size=10))
    fit = fit_student_t(sample, min_obs=100)
    grid = build_distribution_grid(sample, fit)
    assert grid.empty
