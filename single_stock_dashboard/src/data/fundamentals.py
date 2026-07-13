"""Financial-statement retrieval. Retrieval only - normalization lives in analytics."""
from __future__ import annotations

import pandas as pd
import yfinance as yf

from src.validation.schemas import FinancialStatements


def _fetch(getter) -> pd.DataFrame:
    """Call a yfinance statement property defensively; empty frame on failure."""
    try:
        df = getter()
        if df is None or df.empty:
            return pd.DataFrame()
        return df
    except Exception:
        return pd.DataFrame()


def get_financial_statements(ticker: str) -> FinancialStatements:
    """Retrieve quarterly statements, falling back to annual per statement.

    The frequency actually used is recorded on the result so the dashboard
    can label it explicitly (PRD 6.3).
    """
    t = yf.Ticker(ticker)
    result = FinancialStatements()

    pairs = [
        ("income", lambda: t.quarterly_income_stmt, lambda: t.income_stmt),
        ("balance", lambda: t.quarterly_balance_sheet, lambda: t.balance_sheet),
        ("cashflow", lambda: t.quarterly_cashflow, lambda: t.cashflow),
    ]
    for name, quarterly, annual in pairs:
        df = _fetch(quarterly)
        freq = "quarterly"
        if df.empty:
            df = _fetch(annual)
            freq = "annual" if not df.empty else None
        setattr(result, name, df if not df.empty else None)
        setattr(result, f"{name}_frequency", freq)
    return result
