"""dlt pipeline that loads EOD quotes from eodhd.com into DuckDB via the REST API helper."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any, Dict, List

import dlt
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from dlt.sources.rest_api import rest_api_source, RESTAPIConfig

DUCKDB_PATH = Path("data/market_insight.duckdb")
BASE_URL = "https://eodhd.com/api"
TABLE_NAME = "daily_bars"


def _symbol_slug(symbol: str) -> str:
    return symbol.lower().replace(".", "_").replace("-", "_")


def _make_symbol_mapper(symbol: str):
    def _map(row: Dict[str, Any]) -> Dict[str, Any]:
        row["symbol"] = symbol
        return row

    return _map


def _build_rest_config(symbols: Sequence[str], api_token: str) -> RESTAPIConfig:
    resources: List[Dict[str, Any]] = []
    for symbol in symbols:
        resources.append(
            {
                "name": f"eod_{_symbol_slug(symbol)}",
                "endpoint": {
                    "path": f"eod/{symbol}",
                    "params": {
                        "api_token": api_token,
                        "fmt": "json",
                        "period": "d",
                        "order": "a",
                    },
                    "response_actions": [
                        {"status_code": 403, "action": "ignore"},
                        {"status_code": 404, "action": "ignore"},
                    ],
                },
                "processing_steps": [
                    {"map": _make_symbol_mapper(symbol)},
                ],
            }
        )

    # Create a session with SSL verification disabled
    session = requests.Session()
    session.verify = False

    return {
        "client": {"base_url": BASE_URL, "paginator": "single_page", "session": session},
        "resource_defaults": {
            "table_name": TABLE_NAME,
            "primary_key": ["symbol", "date"],
            "write_disposition": "merge",
        },
        "resources": resources,
    }


def load_eod_history(symbols: Sequence[str], api_token: str) -> None:
    """Run the dlt REST API pipeline so DuckDB has a consolidated daily bar table."""
    DUCKDB_PATH.parent.mkdir(parents=True, exist_ok=True)
    pipeline = dlt.pipeline(
        pipeline_name="market_insight",
        destination=dlt.destinations.duckdb(credentials={"database": str(DUCKDB_PATH)}),
        dataset_name="market_data",
    )
    rest_source = rest_api_source(_build_rest_config(symbols, api_token), name="eodhd")
    pipeline.run(rest_source)
