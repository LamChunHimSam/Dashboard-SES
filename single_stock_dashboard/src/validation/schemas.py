"""Typed containers passed between pipeline stages.

Dataclasses are used instead of pydantic to keep the dependency footprint
small; every container tolerates missing (None) values so a failure in one
section never blocks another.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

import pandas as pd


@dataclass
class Metadata:
    """Company information from yfinance ``Ticker.info``.

    ``raw_fields`` maps each displayed metric name to the yfinance field it
    came from, so the data-quality panel can show provenance.
    """

    ticker: str
    name: Optional[str] = None
    exchange: Optional[str] = None
    quote_type: Optional[str] = None
    currency: Optional[str] = None
    country: Optional[str] = None
    current_price: Optional[float] = None
    market_cap: Optional[float] = None
    trailing_pe: Optional[float] = None
    forward_pe: Optional[float] = None
    beta: Optional[float] = None
    week52_low: Optional[float] = None
    week52_high: Optional[float] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    raw_fields: dict = field(default_factory=dict)


@dataclass
class BenchmarkSelection:
    ticker: str
    rule: str  # "ticker_override" | "exchange" | "country" | "default" | "manual"
    is_manual: bool = False


@dataclass
class FinancialStatements:
    income: Optional[pd.DataFrame] = None
    balance: Optional[pd.DataFrame] = None
    cashflow: Optional[pd.DataFrame] = None
    # "quarterly" or "annual", per statement
    income_frequency: Optional[str] = None
    balance_frequency: Optional[str] = None
    cashflow_frequency: Optional[str] = None


@dataclass
class StudentTFit:
    df: float
    loc: float
    scale: float
    n_obs: int
    success: bool = True
    message: str = ""


@dataclass
class RegressionResult:
    alpha: float
    beta: float
    r_squared: float
    residual_std_daily: float
    n_obs: int
    stock_vol_annual: float
    index_vol_annual: float


@dataclass
class VolDecomposition:
    beta: float
    r_squared: float
    stock_vol_annual: float
    index_vol_annual: float
    systematic_vol: float
    idiosyncratic_vol: float
    n_obs: int


@dataclass
class SelectedMetric:
    """An income-statement metric resolved through the alias hierarchy."""

    label: Optional[str] = None       # row label actually used
    display_name: Optional[str] = None  # what to call it on the chart
    values: Optional[pd.Series] = None

    @property
    def available(self) -> bool:
        return self.label is not None and self.values is not None


@dataclass
class BalanceSheetSnapshot:
    period: Optional[pd.Timestamp] = None
    currency: Optional[str] = None
    frequency: Optional[str] = None
    current_assets: Optional[float] = None
    non_current_assets: Optional[float] = None
    total_assets: Optional[float] = None
    current_liabilities: Optional[float] = None
    non_current_liabilities: Optional[float] = None
    total_liabilities: Optional[float] = None
    equity: Optional[float] = None
    constructed_assets: Optional[float] = None
    constructed_financing: Optional[float] = None
    difference: Optional[float] = None
    mismatch_pct: Optional[float] = None
    status: str = "unavailable"  # "green" | "amber" | "red" | "unavailable"
    derivations: list = field(default_factory=list)  # human-readable notes
    warnings: list = field(default_factory=list)


@dataclass
class DataQuality:
    missing_fields: list = field(default_factory=list)
    fallbacks_used: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    observation_counts: dict = field(default_factory=dict)
    benchmark_rule: Optional[str] = None
    statement_frequency: dict = field(default_factory=dict)
    retrieval_timestamp: Optional[str] = None

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def error(self, message: str) -> None:
        self.errors.append(message)

    def missing(self, field_name: str) -> None:
        self.missing_fields.append(field_name)

    def fallback(self, message: str) -> None:
        self.fallbacks_used.append(message)


@dataclass
class PipelineResult:
    """Everything the dashboard needs, in one object (PRD section 12.2)."""

    metadata: Optional[Metadata] = None
    benchmark: Optional[BenchmarkSelection] = None
    prices: Optional[pd.DataFrame] = None
    benchmark_prices: Optional[pd.DataFrame] = None
    volatility: dict = field(default_factory=dict)
    return_distributions: dict = field(default_factory=dict)
    regression: Optional[VolDecomposition] = None
    income_statement: dict = field(default_factory=dict)
    balance_sheet: Optional[BalanceSheetSnapshot] = None
    cash_flow: Optional[pd.DataFrame] = None
    events: Optional[pd.DataFrame] = None
    vol_events: Optional[pd.DataFrame] = None
    holders: dict = field(default_factory=dict)
    data_quality: DataQuality = field(default_factory=DataQuality)
    settings: dict = field(default_factory=dict)
    error: Optional[str] = None  # fatal error message, if the run failed


def to_float(value: Any) -> Optional[float]:
    """Coerce a yfinance field to float, returning None for anything invalid."""
    if value is None:
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    if result != result:  # NaN
        return None
    return result
