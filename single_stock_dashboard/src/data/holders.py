"""Ownership-structure retrieval (institutional / insider / retail split
and top institutional holders). Retrieval only."""
from __future__ import annotations

from typing import Optional

import pandas as pd
import yfinance as yf

from src.validation.schemas import to_float


def get_ownership(ticker: str) -> dict:
    """Ownership split and top institutional holders from yfinance.

    Returns a dict with ``insider_pct``, ``institution_pct``, ``retail_pct``
    (fractions of shares outstanding; None where unavailable) and
    ``top_institutions`` (list of {holder, pct_held, value} dicts, up to 10,
    used to seed the AI prompt).
    """
    t = yf.Ticker(ticker)
    result = {"insider_pct": None, "institution_pct": None, "retail_pct": None,
              "top_institutions": [], "warnings": []}

    try:
        info = t.info or {}
    except Exception:
        info = {}
    insider = to_float(info.get("heldPercentInsiders"))
    institution = to_float(info.get("heldPercentInstitutions"))

    # Fallback: the major_holders table carries the same fields.
    if insider is None or institution is None:
        try:
            mh = t.major_holders
            if mh is not None and not mh.empty:
                values = mh.iloc[:, 0] if mh.shape[1] == 1 else mh.set_index(mh.columns[0]).iloc[:, 0]
                insider = insider if insider is not None else to_float(values.get("insidersPercentHeld"))
                institution = institution if institution is not None else to_float(values.get("institutionsPercentHeld"))
        except Exception:
            pass

    result["insider_pct"] = insider
    result["institution_pct"] = institution
    if insider is not None and institution is not None:
        # Institutional % can exceed shares outstanding on Yahoo (float
        # quirks, double counting); clamp so the residual is never negative.
        result["retail_pct"] = max(0.0, 1.0 - insider - institution)
        if insider + institution > 1.0:
            result["warnings"].append(
                "Reported insider + institutional ownership exceeds 100%; "
                "retail/other shown as 0%.")

    try:
        ih = t.institutional_holders
        if ih is not None and not ih.empty:
            pct_col = next((c for c in ih.columns if c.lower() in ("pctheld", "% out")), None)
            for _, row in ih.head(10).iterrows():
                result["top_institutions"].append({
                    "holder": str(row.get("Holder", "")),
                    "pct_held": to_float(row.get(pct_col)) if pct_col else None,
                    "value": to_float(row.get("Value")),
                })
    except Exception:
        result["warnings"].append("Top institutional holders unavailable.")

    return result
