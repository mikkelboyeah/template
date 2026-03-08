"""dlt pipeline that loads sample data into DuckDB via the REST API helper."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import dlt
from dlt.sources.rest_api import rest_api_source, RESTAPIConfig

DUCKDB_PATH = Path("data/db.duckdb")
BASE_URL = "https://jsonplaceholder.typicode.com"
TABLE_NAME = "users"


def _build_rest_config() -> RESTAPIConfig:
    resources: List[Dict[str, Any]] = [
        {
            "name": "sample_users",
            "endpoint": {
                "path": "users",
            },
        }
    ]

    return {
        "client": {"base_url": BASE_URL, "paginator": "single_page"},
        "resource_defaults": {
            "table_name": TABLE_NAME,
            "write_disposition": "replace",
        },
        "resources": resources,
    }


def load_data() -> None:
    """Run the dlt REST API pipeline so DuckDB has sample data."""
    DUCKDB_PATH.parent.mkdir(parents=True, exist_ok=True)
    pipeline = dlt.pipeline(
        pipeline_name="template_pipeline",
        destination=dlt.destinations.duckdb(credentials={"database": str(DUCKDB_PATH)}),
        dataset_name="raw_data",
    )
    rest_source = rest_api_source(_build_rest_config(), name="sample_api")
    pipeline.run(rest_source)
