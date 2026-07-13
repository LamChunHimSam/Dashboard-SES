"""User-supplied AI commentary: prompt packaging and upload parsing.

The dashboard never calls an AI service itself. One round trip:

1. ``build_ai_prompt`` packages one run's analytics into a self-contained
   prompt (with the exact JSON reply schema embedded, dates pre-filled).
2. The assistant's reply — saved as .json, .md or .txt — is dragged back in
   and parsed by ``parse_commentary_file``.

Schema v2 sections: summary, return_events, vol_events, holders, gap_risk,
comparables. v1 replies (events as plain strings) still parse. Parsing is
deliberately forgiving (fenced JSON, loose date formats, strings where
objects are expected) and never raises on malformed input.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Optional

import pandas as pd

from src.reporting.formatting import fmt_compact, fmt_date, fmt_ratio, fmt_return, fmt_vol

DISCLAIMER = ("User-supplied AI commentary — generated outside this application. "
              "Verify all claims independently; not investment advice.")

EVENT_CATEGORIES = ["Earnings", "Guidance", "Macro", "Rates/CPI", "Tariffs/Trade",
                    "Regulatory/Legal", "Product", "Analyst action", "M&A",
                    "Sector move", "Company-specific other", "Unknown"]


@dataclass
class AICommentary:
    summary_md: Optional[str] = None
    event_notes: dict = field(default_factory=dict)      # ISO date -> {headline, category}
    vol_event_notes: dict = field(default_factory=dict)  # ISO date -> {headline, category}
    holders: list = field(default_factory=list)          # [{name, pct, note}]
    gap_risk: dict = field(default_factory=dict)         # {"up": [...], "down": [...]}
    comparables: list = field(default_factory=list)      # [{ticker, name, rationale}]
    source_format: str = "markdown"
    warnings: list = field(default_factory=list)

    @property
    def available(self) -> bool:
        return bool(self.summary_md or self.event_notes or self.vol_event_notes
                    or self.holders or self.gap_risk or self.comparables)


def _strip_code_fences(text: str) -> str:
    match = re.fullmatch(r"\s*```[a-zA-Z]*\s*\n(.*)\n\s*```\s*", text, re.DOTALL)
    return match.group(1) if match else text


def _normalize_date_key(key: str) -> Optional[str]:
    try:
        return pd.Timestamp(str(key).strip()).strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return None


def _normalize_event_note(value) -> Optional[dict]:
    """Accept {'headline':..,'category':..} or a bare string."""
    if isinstance(value, dict):
        headline = str(value.get("headline") or value.get("note") or "").strip()
        category = str(value.get("category") or "").strip() or None
        return {"headline": headline, "category": category} if headline else None
    if isinstance(value, str) and value.strip():
        return {"headline": value.strip(), "category": None}
    return None


def _parse_event_map(raw, warnings: list, label: str) -> dict:
    notes = {}
    if not isinstance(raw, dict):
        if raw is not None:
            warnings.append(f"'{label}' was not an object; ignored.")
        return notes
    for key, value in raw.items():
        iso = _normalize_date_key(key)
        note = _normalize_event_note(value)
        if iso and note:
            notes[iso] = note
        elif iso is None:
            warnings.append(f"Ignored {label} key '{key}' (not a date).")
    return notes


def parse_commentary_file(filename: str, data: bytes) -> AICommentary:
    """Parse an uploaded commentary file; never raises on malformed input."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("latin-1", errors="replace")
    text = _strip_code_fences(text.strip())
    if not text:
        return AICommentary(warnings=["Uploaded file is empty."])

    looks_json = filename.lower().endswith(".json") or text.lstrip().startswith("{")
    if not looks_json:
        return AICommentary(summary_md=text, source_format="markdown")

    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        return AICommentary(
            summary_md=text, source_format="markdown",
            warnings=[f"File looked like JSON but failed to parse ({exc}); "
                      "rendered as plain text instead."])
    if not isinstance(payload, dict):
        return AICommentary(summary_md=text, source_format="markdown",
                            warnings=["JSON root is not an object; rendered as text."])

    c = AICommentary(source_format="json")
    summary = payload.get("summary") or payload.get("commentary")
    if isinstance(summary, str) and summary.strip():
        c.summary_md = summary.strip()

    # v2 'return_events'; v1 used 'events' / 'event_attribution'.
    c.event_notes = _parse_event_map(
        payload.get("return_events") or payload.get("events")
        or payload.get("event_attribution"), c.warnings, "return_events")
    c.vol_event_notes = _parse_event_map(payload.get("vol_events"), c.warnings, "vol_events")

    raw_holders = payload.get("holders")
    if isinstance(raw_holders, list):
        for item in raw_holders[:5]:
            if not isinstance(item, dict):
                continue
            name = str(item.get("name") or item.get("holder") or "").strip()
            if not name:
                continue
            pct = item.get("pct") or item.get("pct_held") or item.get("percentage")
            try:
                pct = float(pct) if pct is not None else None
            except (TypeError, ValueError):
                pct = None
            c.holders.append({"name": name, "pct": pct,
                              "note": str(item.get("note") or "").strip()})
    elif raw_holders is not None:
        c.warnings.append("'holders' was not a list; ignored.")

    raw_gap = payload.get("gap_risk")
    if isinstance(raw_gap, dict):
        for side in ("up", "down"):
            points = raw_gap.get(side)
            if isinstance(points, list):
                cleaned = [str(p).strip() for p in points if str(p).strip()][:3]
                if cleaned:
                    c.gap_risk[side] = cleaned
    elif raw_gap is not None:
        c.warnings.append("'gap_risk' was not an object; ignored.")

    raw_comps = payload.get("comparables")
    if isinstance(raw_comps, list):
        for item in raw_comps[:5]:
            if isinstance(item, str):
                item = {"ticker": item}
            if not isinstance(item, dict):
                continue
            ticker = str(item.get("ticker") or "").strip().upper()
            if not ticker:
                continue
            c.comparables.append({
                "ticker": ticker,
                "name": str(item.get("name") or "").strip(),
                "rationale": str(item.get("rationale") or "").strip(),
            })
    elif raw_comps is not None:
        c.warnings.append("'comparables' was not a list; ignored.")

    if not c.available:
        c.warnings.append("JSON parsed but contained no recognized content.")
    return c


def _event_schema_block(dates: list) -> str:
    if not dates:
        return "  {}"
    return ",\n".join(
        f'    "{d}": {{"headline": "<one concise headline for this date>", '
        f'"category": "<one of: {" | ".join(EVENT_CATEGORIES)}>"}}'
        for d in dates)


def build_ai_prompt(result) -> str:
    """Package one run's analytics into a self-contained prompt (markdown).

    Embeds the exact JSON reply schema with real dates pre-filled so the
    round trip needs no manual reformatting and parses deterministically.
    """
    meta = result.metadata
    bench = result.benchmark
    latest = result.volatility.get("latest", {})
    reg = result.regression
    cur = meta.currency or ""

    lines = [
        "You are assisting with initial underwriting research for an option on a "
        "single stock. You have web search: USE IT for every dated event below — "
        "find what actually happened on or immediately before each date. Do not "
        "invent numbers; use only the data provided here plus what you verify by "
        "searching.",
        "",
        "## Company",
        f"- {meta.name or meta.ticker} ({meta.ticker}), {meta.exchange or 'N/A'}, "
        f"{meta.sector or 'N/A'} / {meta.industry or 'N/A'}",
        f"- Price {fmt_compact(meta.current_price, cur)}, market cap "
        f"{fmt_compact(meta.market_cap, cur)}, trailing P/E {fmt_ratio(meta.trailing_pe)}, "
        f"beta (Yahoo) {fmt_ratio(meta.beta)}",
        "",
        "## Volatility (annualized)",
        f"- Yang-Zhang: 21d {fmt_vol(latest.get('yz_21d'))}, "
        f"63d {fmt_vol(latest.get('yz_63d'))}, 252d {fmt_vol(latest.get('yz_252d'))}",
        f"- 30d realized-vol spread vs {bench.ticker}: {fmt_vol(latest.get('rv_spread'))}",
    ]
    if reg:
        lines.append(
            f"- Market model ({reg.n_obs}d vs {bench.ticker}): beta {fmt_ratio(reg.beta)}, "
            f"R² {fmt_ratio(reg.r_squared)}, systematic vol {fmt_vol(reg.systematic_vol)}, "
            f"idiosyncratic vol {fmt_vol(reg.idiosyncratic_vol)}")

    income = result.income_statement or {}
    view = income.get("view")
    if isinstance(view, pd.DataFrame) and not view.empty:
        lines += ["", f"## Financials ({income.get('frequency', 'quarterly')}, {cur})"]
        op = income.get("operating_metric")
        op_name = op.display_name if op and op.available else None
        for period, row in view.iterrows():
            parts = [f"revenue {fmt_compact(row['revenue'])}"]
            if op_name and pd.notna(row["operating"]):
                parts.append(f"{op_name} {fmt_compact(row['operating'])}")
            if pd.notna(row["net_income"]):
                parts.append(f"net income {fmt_compact(row['net_income'])}")
            lines.append(f"- {fmt_date(period)}: " + ", ".join(parts))

    # Return events (large absolute moves, either direction).
    events = result.events
    return_dates = ([pd.Timestamp(d).strftime("%Y-%m-%d") for d in events.index]
                    if events is not None and not events.empty else [])
    lines += ["", "## Large absolute return days (search each date; attribute the move)"]
    if return_dates:
        for date, row in events.iterrows():
            lines.append(f"- {pd.Timestamp(date).strftime('%Y-%m-%d')}: "
                         f"return {fmt_return(row['daily_return'])}, "
                         f"z-score {fmt_ratio(row['zscore'])}, "
                         f"overnight gap {fmt_return(row['overnight_gap'])}")
    else:
        lines.append("- None met the z-score threshold.")

    # Vol-spike events on the 21d Yang-Zhang.
    vol_events = result.vol_events
    vol_dates = ([pd.Timestamp(d).strftime("%Y-%m-%d") for d in vol_events.index]
                 if vol_events is not None and not vol_events.empty else [])
    lines += ["", "## Largest 3-day moves in 21d realized vol (search each date; "
                  "what news drove the vol change). Note: a vol DECLINE can be "
                  "mechanical — a prior shock rolling out of the 21-day window — "
                  "say so if you find no news."]
    if vol_dates:
        for date, row in vol_events.iterrows():
            lines.append(f"- {pd.Timestamp(date).strftime('%Y-%m-%d')}: 21d vol moved "
                         f"{fmt_vol(row['vol_before'])} → {fmt_vol(row['vol_after'])} "
                         f"({row['change'] * 100:+.1f} vol points in 3 trading days)")
    else:
        lines.append("- No distinct vol spikes identified.")

    # Ownership seed data.
    holders = result.holders or {}
    lines += ["", "## Ownership (from Yahoo Finance; verify and enrich)"]
    if holders.get("institution_pct") is not None:
        lines.append(f"- Institutional {holders['institution_pct']:.1%}, "
                     f"insider {(holders.get('insider_pct') or 0):.1%}, "
                     f"retail/other {(holders.get('retail_pct') or 0):.1%}")
    top = holders.get("top_institutions") or []
    for h in top[:10]:
        pct = f"{h['pct_held']:.2%}" if h.get("pct_held") is not None else "n/a"
        lines.append(f"- {h['holder']}: {pct}")
    lines.append(
        "For the reply's 'holders' list: identify the TOP 5 shareholders overall "
        "(institutions, insiders, founders — search for current 13F/13D and insider "
        "data), each with percentage held and a short note on who they are and any "
        "notable recent activity (buyer, seller, founder, CEO, activist, passive index).")

    lines += [
        "",
        "## Gap risk",
        "Identify exactly 3 concise gap-UP risks (specific upcoming or plausible "
        "catalysts that could gap the stock up overnight) and 3 gap-DOWN risks. "
        "Each one sentence, specific to this company (earnings dates, product "
        "events, regulatory decisions, litigation, macro exposure).",
        "",
        "## Comparables",
        "Propose 3-5 comparable LISTED companies with LIQUID exchange-traded "
        "options, chosen for similar business model, risk drivers and market-cap "
        "scale (not merely same sector). Their implied-vol term structures will "
        "be used to benchmark where this stock's IV should price. For each: "
        "exchange ticker (US-listed preferred where a close comp exists), company "
        "name, and a one-sentence rationale.",
        "",
        "## Required reply format",
        "Reply with ONE raw JSON object and NOTHING else — no code fences, no "
        "preamble, no trailing commentary. Use exactly these keys and shapes "
        "(dates must match the keys shown):",
        "{",
        '  "schema_version": 2,',
        '  "summary": "<markdown commentary: volatility regime, systematic vs '
        'idiosyncratic character, fundamental trajectory, ownership colour, key '
        'underwriting risks; ~250-350 words>",',
        '  "return_events": {',
        _event_schema_block(return_dates),
        "  },",
        '  "vol_events": {',
        _event_schema_block(vol_dates),
        "  },",
        '  "holders": [',
        '    {"name": "<holder>", "pct": <percent held as number, e.g. 6.5>, '
        '"note": "<who they are / notable activity>"}',
        "    // exactly 5 entries",
        "  ],",
        '  "gap_risk": {',
        '    "up": ["<risk 1>", "<risk 2>", "<risk 3>"],',
        '    "down": ["<risk 1>", "<risk 2>", "<risk 3>"]',
        "  },",
        '  "comparables": [',
        '    {"ticker": "<EXCHANGE TICKER>", "name": "<company>", '
        '"rationale": "<one sentence>"}',
        "    // 3 to 5 entries",
        "  ]",
        "}",
        "Rules: valid JSON only (remove the // comment lines); every date key "
        "exactly as listed above in YYYY-MM-DD; 'category' must be one of the "
        "listed options; if you cannot verify an event after searching, use "
        'category "Unknown" and say so in the headline; percentages as plain '
        "numbers (6.5 not \"6.5%\").",
    ]
    return "\n".join(lines)
