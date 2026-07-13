import pandas as pd
import pytest

from src.data.benchmark import select_benchmark
from src.validation.checks import check_price_history, clean_price_history
from src.validation.schemas import Metadata

CONFIG = {
    "ticker_overrides": {"0005.HK": "^HSI"},
    "exchange_map": {"NMS": "^IXIC", "LSE": "^FTSE"},
    "country_map": {"Japan": "^N225"},
    "default": "^GSPC",
}


def test_manual_override_wins():
    meta = Metadata(ticker="0005.HK", exchange="HKG")
    sel = select_benchmark(meta, CONFIG, manual_override="^FTSE")
    assert sel.ticker == "^FTSE" and sel.is_manual and sel.rule == "manual"


def test_ticker_override_beats_exchange():
    meta = Metadata(ticker="0005.HK", exchange="NMS")
    assert select_benchmark(meta, CONFIG).ticker == "^HSI"


def test_exchange_mapping():
    meta = Metadata(ticker="AAPL", exchange="NMS")
    sel = select_benchmark(meta, CONFIG)
    assert sel.ticker == "^IXIC" and "exchange" in sel.rule


def test_country_fallback():
    meta = Metadata(ticker="6758.T", exchange="UNKNOWN", country="Japan")
    sel = select_benchmark(meta, CONFIG)
    assert sel.ticker == "^N225" and "country" in sel.rule


def test_default_fallback():
    meta = Metadata(ticker="XXXX", exchange=None, country=None)
    sel = select_benchmark(meta, CONFIG)
    assert sel.ticker == "^GSPC" and sel.rule == "default"


def test_price_checks_flag_bad_rows(ohlc_prices):
    damaged = ohlc_prices.copy()
    damaged.iloc[10, damaged.columns.get_loc("High")] = damaged.iloc[10]["Low"] * 0.5
    warnings = check_price_history(damaged)
    assert any("High" in w for w in warnings)


def test_price_checks_raise_on_empty():
    with pytest.raises(ValueError):
        check_price_history(pd.DataFrame())


def test_clean_drops_duplicates_and_sorts(ohlc_prices):
    doubled = pd.concat([ohlc_prices, ohlc_prices.iloc[[5]]]).sample(frac=1, random_state=1)
    cleaned = clean_price_history(doubled)
    assert cleaned.index.is_monotonic_increasing
    assert not cleaned.index.duplicated().any()
    assert len(cleaned) == len(ohlc_prices)
