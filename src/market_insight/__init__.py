"""Lightweight CLI entrypoint for triggering the EODHD ingestion pipeline."""

from __future__ import annotations

import os
from typing import List

from .pipeline import load_eod_history

DEFAULT_SYMBOLS = ("AAPL.US", "TSLA.US", "VTI.US", "AMZN.US", "BTC-USD", "EUR-USD")


def _parse_symbols(raw_symbols: str) -> List[str]:
    return [symbol.strip().upper() for symbol in raw_symbols.split(",") if symbol.strip()]


def main() -> None:
    """Load daily EOD quotes from EODHD into DuckDB via dlt's REST API helper."""
    api_token = os.getenv("EODHD_API_TOKEN", "DEMO")
    if api_token == "DEMO":
        print(
            "Using the EODHD DEMO API key; set EODHD_API_TOKEN (e.g. demo5 or a paid token) "
            "for larger workloads."
        )

    symbols_value = os.getenv("EODHD_SYMBOLS", ",".join(DEFAULT_SYMBOLS))
    symbols = _parse_symbols(symbols_value)
    if not symbols:
        print("Provide at least one comma-separated ticker via the EODHD_SYMBOLS environment variable.")
        return

    load_eod_history(symbols, api_token)
    print(
        "Loaded daily bars for "
        f"{', '.join(symbols)} into DuckDB at data/market_insight.duckdb "
        "with dataset 'market_data' (table market_data.daily_bars)."
    )
