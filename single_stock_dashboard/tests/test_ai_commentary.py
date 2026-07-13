import json

import numpy as np
import pandas as pd
import pytest

from src.reporting.ai_commentary import build_ai_prompt, parse_commentary_file
from src.validation.schemas import BenchmarkSelection, Metadata, PipelineResult


def test_parse_v1_json_with_string_events_still_works():
    payload = {
        "summary": "Elevated short-dated vol vs long-run average.",
        "events": {"2026-06-25": "Broad tech selloff after CPI surprise."},
    }
    c = parse_commentary_file("reply.json", json.dumps(payload).encode())
    assert c.available and c.source_format == "json"
    assert c.summary_md.startswith("Elevated")
    note = c.event_notes["2026-06-25"]
    assert note["headline"].startswith("Broad tech")
    assert note["category"] is None


def test_parse_v2_full_schema():
    payload = {
        "schema_version": 2,
        "summary": "Full commentary.",
        "return_events": {
            "2026-06-25": {"headline": "CPI shock selloff.", "category": "Macro"},
        },
        "vol_events": {
            "2026-03-02": {"headline": "Earnings beat, vol crush.", "category": "Earnings"},
        },
        "holders": [
            {"name": "BlackRock", "pct": 6.5, "note": "Passive index giant."},
            {"name": "Tim Cook", "pct": 0.02, "note": "CEO; routine 10b5-1 seller."},
        ],
        "gap_risk": {
            "up": ["Product launch surprise.", "M&A rumor.", "Buyback upsizing."],
            "down": ["Tariff escalation.", "DOJ ruling.", "Guidance cut."],
        },
        "comparables": [
            {"ticker": "msft", "name": "Microsoft", "rationale": "Mega-cap platform."},
            "GOOGL",
        ],
    }
    c = parse_commentary_file("reply.json", json.dumps(payload).encode())
    assert c.event_notes["2026-06-25"]["category"] == "Macro"
    assert c.vol_event_notes["2026-03-02"]["headline"].startswith("Earnings beat")
    assert len(c.holders) == 2 and c.holders[0]["pct"] == 6.5
    assert len(c.gap_risk["up"]) == 3 and len(c.gap_risk["down"]) == 3
    # Tickers normalized; bare-string comp accepted.
    assert [comp["ticker"] for comp in c.comparables] == ["MSFT", "GOOGL"]
    assert not c.warnings


def test_parse_v2_truncates_excess_entries():
    payload = {
        "holders": [{"name": f"H{i}", "pct": i} for i in range(9)],
        "gap_risk": {"up": [f"r{i}" for i in range(6)]},
        "comparables": [f"T{i}" for i in range(8)],
    }
    c = parse_commentary_file("r.json", json.dumps(payload).encode())
    assert len(c.holders) == 5
    assert len(c.gap_risk["up"]) == 3
    assert len(c.comparables) == 5


def test_parse_v2_bad_shapes_warn_but_do_not_fail():
    payload = {"summary": "ok", "holders": "not-a-list", "gap_risk": [1, 2],
               "comparables": {"a": 1}}
    c = parse_commentary_file("r.json", json.dumps(payload).encode())
    assert c.summary_md == "ok"
    assert c.holders == [] and c.gap_risk == {} and c.comparables == []
    assert len(c.warnings) == 3


def test_parse_json_in_code_fences():
    text = '```json\n{"summary": "Fenced reply."}\n```'
    c = parse_commentary_file("reply.md", text.encode())
    assert c.source_format == "json"
    assert c.summary_md == "Fenced reply."


def test_parse_json_normalizes_date_keys():
    payload = {"events": {"25 Jun 2026": "Something happened."}}
    c = parse_commentary_file("r.json", json.dumps(payload).encode())
    assert list(c.event_notes) == ["2026-06-25"]


def test_parse_json_ignores_non_date_keys_with_warning():
    payload = {"summary": "ok", "events": {"not-a-date": "note"}}
    c = parse_commentary_file("r.json", json.dumps(payload).encode())
    assert c.event_notes == {}
    assert any("not-a-date" in w for w in c.warnings)


def test_parse_malformed_json_falls_back_to_text():
    c = parse_commentary_file("r.json", b'{"summary": broken')
    assert c.source_format == "markdown"
    assert c.summary_md is not None
    assert any("failed to parse" in w for w in c.warnings)


def test_parse_plain_markdown():
    c = parse_commentary_file("notes.md", "## Risk view\nHigh idio vol.".encode())
    assert c.source_format == "markdown"
    assert c.available


def test_parse_empty_file():
    c = parse_commentary_file("empty.txt", b"")
    assert not c.available
    assert c.warnings


@pytest.fixture
def minimal_result():
    result = PipelineResult()
    result.metadata = Metadata(ticker="TEST", name="Test Corp", currency="USD",
                               exchange="NYQ", sector="Tech", current_price=100.0,
                               market_cap=5e9, trailing_pe=20.0, beta=1.2)
    result.benchmark = BenchmarkSelection(ticker="^GSPC", rule="default")
    result.volatility = {"latest": {"yz_21d": 0.30, "yz_63d": 0.28,
                                    "yz_252d": 0.25, "rv_spread": 0.10}}
    dates = pd.to_datetime(["2026-06-01", "2026-03-15"])
    result.events = pd.DataFrame({
        "daily_return": [-0.08, 0.07], "zscore": [-4.0, 3.4],
        "open_to_close": [-0.05, 0.05], "overnight_gap": [-0.03, 0.02],
        "yz_21d": [0.35, 0.30],
    }, index=dates)
    result.vol_events = pd.DataFrame({
        "vol_before": [0.25], "vol_after": [0.45], "change": [0.20],
    }, index=pd.DatetimeIndex(pd.to_datetime(["2026-05-10"]), name="date"))
    result.holders = {"insider_pct": 0.02, "institution_pct": 0.60, "retail_pct": 0.38,
                      "top_institutions": [{"holder": "BlackRock Inc.",
                                            "pct_held": 0.065, "value": 1e9}]}
    return result


def test_prompt_contains_all_sections_and_schema(minimal_result):
    prompt = build_ai_prompt(minimal_result)
    assert "Test Corp (TEST)" in prompt
    assert "30.0%" in prompt                    # 21d YZ
    assert "2026-06-01" in prompt               # return-event date
    assert "2026-05-10" in prompt               # vol-event date
    assert "25.0% → 45.0%" in prompt            # vol move
    assert "BlackRock Inc." in prompt           # holder seed
    assert '"return_events"' in prompt and '"vol_events"' in prompt
    assert '"gap_risk"' in prompt and '"comparables"' in prompt
    assert '"schema_version": 2' in prompt
    # Round trip: a reply following the schema parses cleanly.
    reply = {"schema_version": 2, "summary": "text",
             "return_events": {"2026-06-01": {"headline": "h", "category": "Macro"}},
             "vol_events": {"2026-05-10": {"headline": "h", "category": "Earnings"}}}
    parsed = parse_commentary_file("r.json", json.dumps(reply).encode())
    assert "2026-06-01" in parsed.event_notes
    assert "2026-05-10" in parsed.vol_event_notes


def test_prompt_handles_missing_sections(minimal_result):
    minimal_result.events = None
    minimal_result.vol_events = None
    minimal_result.regression = None
    minimal_result.holders = {}
    prompt = build_ai_prompt(minimal_result)
    assert "None met the z-score threshold" in prompt
    assert "No distinct vol spikes identified" in prompt
