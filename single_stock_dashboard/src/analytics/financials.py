"""Financial-statement normalization and selection logic (PRD section 9)."""
from __future__ import annotations

from typing import List, Optional, Tuple

import numpy as np
import pandas as pd

from src.validation.schemas import BalanceSheetSnapshot, SelectedMetric

REVENUE_ALIASES = ["Total Revenue", "Operating Revenue", "Revenue"]

OPERATING_METRIC_ALIASES = [
    "EBITDA",
    "Normalized EBITDA",
    "EBIT",
    "Operating Income",
    "Total Operating Income As Reported",
]

NET_INCOME_ALIASES = [
    "Net Income",
    "Net Income Common Stockholders",
    "Net Income Including Noncontrolling Interests",
]

BALANCE_SHEET_ALIASES = {
    "current_assets": ["Current Assets", "Total Current Assets"],
    "non_current_assets": [
        "Total Non Current Assets",
        "Total Non-Current Assets",
        "Non Current Assets",
    ],
    "total_assets": ["Total Assets"],
    "current_liabilities": ["Current Liabilities", "Total Current Liabilities"],
    "non_current_liabilities": [
        "Total Non Current Liabilities Net Minority Interest",
        "Total Non Current Liabilities",
        "Non Current Liabilities",
    ],
    "total_liabilities": ["Total Liabilities Net Minority Interest", "Total Liabilities"],
    "equity": [
        "Stockholders Equity",
        "Total Equity Gross Minority Interest",
        "Common Stock Equity",
    ],
}

OPERATING_CF_ALIASES = ["Operating Cash Flow", "Total Cash From Operating Activities"]
CAPEX_ALIASES = ["Capital Expenditure", "Capital Expenditures"]
FCF_ALIASES = ["Free Cash Flow"]


def normalize_statement_index(statement: pd.DataFrame) -> pd.DataFrame:
    """Sort periods newest-first, coerce columns to timestamps, values to numeric."""
    df = statement.copy()
    try:
        df.columns = pd.to_datetime(df.columns)
    except (ValueError, TypeError):
        pass
    df = df.loc[:, ~pd.Index(df.columns).duplicated(keep="first")]
    df = df.sort_index(axis=1, ascending=False)
    df = df.apply(pd.to_numeric, errors="coerce")
    return df


def _first_matching_row(statement: pd.DataFrame, aliases: List[str]) -> Optional[str]:
    for alias in aliases:
        if alias in statement.index:
            return alias
    return None


def _valid(value) -> bool:
    return value is not None and pd.notna(value) and np.isfinite(value)


def select_four_revenue_valid_periods(
    statement: pd.DataFrame,
    n_periods: int = 4,
) -> Tuple[list, Optional[str]]:
    """Return (periods, revenue_label) per the revenue-anchored rule (PRD 9.1).

    Periods are scanned newest to oldest and kept only where revenue is
    non-null and finite; the returned list is ordered oldest to newest.
    A missing newest quarter therefore never fails the whole chart.
    """
    revenue_label = _first_matching_row(statement, REVENUE_ALIASES)
    if revenue_label is None:
        return [], None

    revenue = statement.loc[revenue_label]
    selected = []
    for period in statement.columns:  # already newest -> oldest
        if _valid(revenue[period]):
            selected.append(period)
        if len(selected) == n_periods:
            break
    return list(reversed(selected)), revenue_label


def select_operating_metric(statement: pd.DataFrame) -> SelectedMetric:
    """Resolve the operating-profit metric through the alias hierarchy.

    A row qualifies only if it has at least one valid value; the chart label
    must reflect the metric actually used (never label EBIT as EBITDA).
    """
    for alias in OPERATING_METRIC_ALIASES:
        if alias in statement.index:
            values = statement.loc[alias]
            if values.notna().any():
                return SelectedMetric(label=alias, display_name=alias, values=values)
    return SelectedMetric()


def select_net_income(statement: pd.DataFrame) -> SelectedMetric:
    for alias in NET_INCOME_ALIASES:
        if alias in statement.index:
            values = statement.loc[alias]
            if values.notna().any():
                return SelectedMetric(label=alias, display_name="Net Income", values=values)
    return SelectedMetric()


def format_period_label(period, frequency: str = "quarterly") -> str:
    """Derive 'Q1 2025'-style labels from a period end date where possible."""
    ts = pd.Timestamp(period)
    if frequency == "quarterly":
        quarter = (ts.month - 1) // 3 + 1
        return f"Q{quarter} {ts.year}"
    return f"FY {ts.year}"


def build_income_statement_view(statement: pd.DataFrame, frequency: str = "quarterly") -> dict:
    """Assemble everything the income-statement chart needs.

    Returns a dict with keys: view (DataFrame indexed by period, columns
    revenue / operating / net_income / margin), labels, operating_metric,
    revenue_label, frequency, warnings.
    """
    warnings: List[str] = []
    normalized = normalize_statement_index(statement)
    periods, revenue_label = select_four_revenue_valid_periods(normalized)

    if not periods:
        return {"view": pd.DataFrame(), "labels": [], "operating_metric": SelectedMetric(),
                "revenue_label": None, "frequency": frequency,
                "warnings": ["No periods with valid revenue found."]}

    if len(periods) < 4:
        warnings.append(f"Only {len(periods)} valid revenue period(s) available (target 4).")

    operating = select_operating_metric(normalized)
    net_income = select_net_income(normalized)
    if not operating.available:
        warnings.append("No operating-profit metric available; showing revenue and net income only.")
    if not net_income.available:
        warnings.append("No net-income row found.")

    revenue = normalized.loc[revenue_label]
    view = pd.DataFrame(index=periods)
    view["revenue"] = [revenue.get(p) for p in periods]
    view["operating"] = [operating.values.get(p) if operating.available else np.nan for p in periods]
    view["net_income"] = [net_income.values.get(p) if net_income.available else np.nan for p in periods]
    # Margin is unavailable (NaN) where revenue is zero or net income missing.
    view["margin"] = np.where(
        (view["revenue"].notna()) & (view["revenue"] != 0) & (view["net_income"].notna()),
        view["net_income"] / view["revenue"],
        np.nan,
    )

    labels = [format_period_label(p, frequency) for p in periods]
    return {"view": view, "labels": labels, "operating_metric": operating,
            "revenue_label": revenue_label, "frequency": frequency, "warnings": warnings}


def _lookup(statement: pd.DataFrame, key: str, period) -> Tuple[Optional[float], Optional[str]]:
    """Find a balance-sheet value via aliases; returns (value, row label used)."""
    for alias in BALANCE_SHEET_ALIASES[key]:
        if alias in statement.index:
            value = statement.loc[alias, period]
            if _valid(value):
                return float(value), alias
    return None, None


def build_balance_sheet_snapshot(
    statement: pd.DataFrame,
    currency: Optional[str] = None,
    frequency: str = "quarterly",
) -> BalanceSheetSnapshot:
    """Latest valid balance-sheet period with reconciliation (PRD 9.4)."""
    snap = BalanceSheetSnapshot(currency=currency, frequency=frequency)
    if statement is None or statement.empty:
        snap.warnings.append("Balance sheet unavailable.")
        return snap

    normalized = normalize_statement_index(statement)

    # Latest period where at least total assets or current assets is present.
    period = None
    for candidate in normalized.columns:
        ta, _ = _lookup(normalized, "total_assets", candidate)
        ca, _ = _lookup(normalized, "current_assets", candidate)
        if ta is not None or ca is not None:
            period = candidate
            break
    if period is None:
        snap.warnings.append("No balance-sheet period with usable asset values.")
        return snap
    snap.period = pd.Timestamp(period)

    snap.current_assets, _ = _lookup(normalized, "current_assets", period)
    snap.total_assets, _ = _lookup(normalized, "total_assets", period)
    snap.current_liabilities, _ = _lookup(normalized, "current_liabilities", period)
    snap.total_liabilities, _ = _lookup(normalized, "total_liabilities", period)
    snap.equity, equity_label = _lookup(normalized, "equity", period)
    if equity_label:
        snap.derivations.append(f"Equity from '{equity_label}'.")

    # Non-current assets: direct, else Total Assets - Current Assets.
    snap.non_current_assets, nca_label = _lookup(normalized, "non_current_assets", period)
    if snap.non_current_assets is None and snap.total_assets is not None and snap.current_assets is not None:
        snap.non_current_assets = snap.total_assets - snap.current_assets
        snap.derivations.append("Non-current assets derived as Total Assets - Current Assets.")

    # Non-current liabilities: direct, else Total Liabilities - Current Liabilities.
    snap.non_current_liabilities, _ = _lookup(normalized, "non_current_liabilities", period)
    if snap.non_current_liabilities is None and snap.total_liabilities is not None and snap.current_liabilities is not None:
        snap.non_current_liabilities = snap.total_liabilities - snap.current_liabilities
        snap.derivations.append("Non-current liabilities derived as Total Liabilities - Current Liabilities.")

    asset_parts = [snap.current_assets, snap.non_current_assets]
    financing_parts = [snap.current_liabilities, snap.non_current_liabilities, snap.equity]
    if any(v is None for v in asset_parts) or any(v is None for v in financing_parts):
        # Do not force reconciliation with incomplete components (PRD 9.4).
        snap.warnings.append(
            "Balance-sheet components could not be fully constructed; "
            "showing available totals without reconciliation."
        )
        return snap

    snap.constructed_assets = sum(asset_parts)
    snap.constructed_financing = sum(financing_parts)
    snap.difference = snap.constructed_assets - snap.constructed_financing
    denominator = max(abs(snap.constructed_assets), abs(snap.constructed_financing))
    if denominator == 0:
        snap.warnings.append("Constructed totals are zero; reconciliation not meaningful.")
        return snap
    snap.mismatch_pct = abs(snap.difference) / denominator

    if snap.mismatch_pct <= 0.01:
        snap.status = "green"
    elif snap.mismatch_pct <= 0.05:
        snap.status = "amber"
    else:
        snap.status = "red"
        snap.warnings.append(
            f"Balance-sheet reconciliation mismatch is {snap.mismatch_pct:.1%} (> 5%)."
        )
    return snap


def build_cash_flow_view(statement: pd.DataFrame, n_periods: int = 4) -> Tuple[pd.DataFrame, List[str]]:
    """Cash-flow table: OCF, capex, FCF for the latest valid periods (PRD 9.5).

    Capex is displayed as a positive outflow magnitude; the raw (signed)
    value is retained in the ``capex_raw`` row. FCF uses reported values
    where available, otherwise OCF - |capex|.
    """
    warnings: List[str] = []
    if statement is None or statement.empty:
        return pd.DataFrame(), ["Cash-flow statement unavailable."]

    normalized = normalize_statement_index(statement)

    ocf_label = _first_matching_row(normalized, OPERATING_CF_ALIASES)
    capex_label = _first_matching_row(normalized, CAPEX_ALIASES)
    fcf_label = _first_matching_row(normalized, FCF_ALIASES)

    if ocf_label is None:
        return pd.DataFrame(), ["Operating cash flow not found in the cash-flow statement."]

    ocf = normalized.loc[ocf_label]
    # Anchor period selection on valid operating cash flow.
    periods = [p for p in normalized.columns if _valid(ocf[p])][:n_periods]
    if not periods:
        return pd.DataFrame(), ["No cash-flow periods with valid operating cash flow."]
    if len(periods) < n_periods:
        warnings.append(f"Only {len(periods)} valid cash-flow period(s) available (target {n_periods}).")
    periods = list(reversed(periods))  # oldest -> newest

    capex_raw = normalized.loc[capex_label] if capex_label else pd.Series(dtype=float)
    fcf_reported = normalized.loc[fcf_label] if fcf_label else pd.Series(dtype=float)

    rows = {"operating_cash_flow": [], "capex": [], "capex_raw": [], "free_cash_flow": []}
    fcf_calculated = False
    for p in periods:
        ocf_v = float(ocf[p])
        raw = capex_raw.get(p)
        capex_mag = abs(float(raw)) if _valid(raw) else np.nan
        fcf_v = fcf_reported.get(p)
        if not _valid(fcf_v):
            fcf_v = ocf_v - capex_mag if not np.isnan(capex_mag) else np.nan
            fcf_calculated = True
        rows["operating_cash_flow"].append(ocf_v)
        rows["capex"].append(capex_mag)
        rows["capex_raw"].append(float(raw) if _valid(raw) else np.nan)
        rows["free_cash_flow"].append(float(fcf_v) if _valid(fcf_v) else np.nan)

    if capex_label is None:
        warnings.append("Capital expenditure not found; FCF unavailable where not reported.")
    if fcf_calculated:
        warnings.append("Free cash flow calculated as OCF - |capex| for some periods (not reported).")

    table = pd.DataFrame(rows, index=periods).T
    return table, warnings
