import numpy as np
import pandas as pd
import pytest

from src.analytics.volatility import select_vol_spikes
from src.data.options_data import atm_iv_from_chain, sanitize_comp_ticker


def _vol_series_with_spikes():
    dates = pd.bdate_range("2024-01-01", periods=300)
    vol = pd.Series(0.25, index=dates)
    # Distinct spike episodes: vol jumps and stays elevated for a while.
    vol.iloc[50:60] = 0.45    # +20 pts at index 50
    vol.iloc[150:160] = 0.55  # +30 pts at index 150
    vol.iloc[250:260] = 0.40  # +15 pts at index 250
    return vol, dates


def test_vol_spikes_picks_largest_distinct_changes():
    vol, dates = _vol_series_with_spikes()
    spikes = select_vol_spikes(vol, change_window=3, n=3, min_separation=5)
    assert len(spikes) == 3
    # Newest first.
    assert spikes.index[0] > spikes.index[1] > spikes.index[2]
    # The two largest-magnitude changes are the +0.30 jump at index 150 and
    # the -0.30 roll-off at index 160 (drops count too: absolute changes).
    magnitudes = sorted(spikes["change"].abs(), reverse=True)
    assert magnitudes[0] == pytest.approx(0.30)
    assert magnitudes[1] == pytest.approx(0.30)
    # Picked dates are pairwise at least 5 trading days apart (deduped).
    positions = [dates.get_loc(d) for d in spikes.index]
    gaps = [abs(a - b) for i, a in enumerate(positions) for b in positions[i + 1:]]
    assert min(gaps) >= 5


def test_vol_spikes_change_matches_definition():
    vol, dates = _vol_series_with_spikes()
    spikes = select_vol_spikes(vol, change_window=3, n=3, min_separation=5)
    for date, row in spikes.iterrows():
        assert row["change"] == pytest.approx(row["vol_after"] - row["vol_before"])
        assert row["vol_after"] == pytest.approx(vol[date])


def test_vol_spikes_dedup_within_one_episode():
    dates = pd.bdate_range("2024-01-01", periods=100)
    vol = pd.Series(0.20, index=dates)
    vol.iloc[50:] = 0.60  # single step: days 50-52 all have big 3d changes
    spikes = select_vol_spikes(vol, change_window=3, n=3, min_separation=5)
    assert len(spikes) == 1  # one episode, never padded with zero-change rows


def test_vol_spikes_empty_series():
    assert select_vol_spikes(pd.Series(dtype=float)).empty


def test_vol_spikes_flat_series_returns_nothing():
    dates = pd.bdate_range("2024-01-01", periods=50)
    assert select_vol_spikes(pd.Series(0.3, index=dates), n=3).empty


# --- options helpers --------------------------------------------------------

def _chain(strikes, ivs):
    return pd.DataFrame({"strike": strikes, "impliedVolatility": ivs})


def test_atm_iv_uses_near_the_money_only():
    calls = _chain([80, 95, 100, 105, 120], [0.9, 0.32, 0.30, 0.28, 0.9])
    puts = _chain([95, 100, 105], [0.34, 0.30, 0.26])
    iv = atm_iv_from_chain(calls, puts, spot=100.0, band=0.05)
    # Median of [0.32, 0.30, 0.28, 0.34, 0.30, 0.26]; the 0.9s are outside the band.
    assert iv == pytest.approx(0.30)


def test_atm_iv_discards_junk_values():
    calls = _chain([100], [1e-05])   # Yahoo placeholder junk
    puts = _chain([100], [0.40])
    assert atm_iv_from_chain(calls, puts, spot=100.0) == pytest.approx(0.40)


def test_atm_iv_none_when_no_usable_contracts():
    calls = _chain([50], [0.5])  # far from spot
    assert atm_iv_from_chain(calls, None, spot=100.0) is None


def test_sanitize_comp_ticker():
    assert sanitize_comp_ticker(" msft ") == "MSFT"
    assert sanitize_comp_ticker("0005.HK") == "0005.HK"
    assert sanitize_comp_ticker("BRK-B") == "BRK-B"
    assert sanitize_comp_ticker("DROP TABLE;") is None
    assert sanitize_comp_ticker("") is None
    assert sanitize_comp_ticker(None) is None
    assert sanitize_comp_ticker("WAYTOOLONGTICKER") is None
