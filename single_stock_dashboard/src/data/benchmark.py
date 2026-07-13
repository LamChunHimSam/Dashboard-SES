"""Automatic benchmark-index mapping (PRD section 7)."""
from __future__ import annotations

from typing import Optional

from src.validation.schemas import BenchmarkSelection, Metadata


def select_benchmark(
    metadata: Metadata,
    config: dict,
    manual_override: Optional[str] = None,
) -> BenchmarkSelection:
    """Map a stock to a benchmark index using the configured hierarchy.

    Order: manual override > ticker override > exchange map > country map > default.
    """
    if manual_override:
        return BenchmarkSelection(ticker=manual_override.strip(), rule="manual", is_manual=True)

    overrides = config.get("ticker_overrides") or {}
    if metadata.ticker in overrides:
        return BenchmarkSelection(ticker=overrides[metadata.ticker], rule="ticker_override")

    exchange_map = config.get("exchange_map") or {}
    if metadata.exchange and metadata.exchange in exchange_map:
        return BenchmarkSelection(
            ticker=exchange_map[metadata.exchange],
            rule=f"exchange ({metadata.exchange})",
        )

    country_map = config.get("country_map") or {}
    if metadata.country and metadata.country in country_map:
        return BenchmarkSelection(
            ticker=country_map[metadata.country],
            rule=f"country ({metadata.country})",
        )

    return BenchmarkSelection(ticker=config.get("default", "^GSPC"), rule="default")
