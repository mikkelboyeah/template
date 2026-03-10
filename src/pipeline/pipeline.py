"""dlt pipeline template for loading data into DuckDB."""

from __future__ import annotations
from pathlib import Path
import dlt

DUCKDB_PATH = Path("data/db.duckdb")

def load_data() -> None:
    """Initialize the DuckDB database and create the raw schema."""
    if not DUCKDB_PATH.exists():
        import sys
        print(f"Error: Database not found at {DUCKDB_PATH}. Please run 'task bootstrap' first.", file=sys.stderr)
        sys.exit(1)
        
    import duckdb
    with duckdb.connect(str(DUCKDB_PATH)) as con:
        con.execute("CREATE SCHEMA IF NOT EXISTS raw;")
        
    # Example dlt pipeline setup for future ingestion:
    # pipeline = dlt.pipeline(
    #     pipeline_name="template_pipeline",
    #     destination=dlt.destinations.duckdb(credentials={"database": str(DUCKDB_PATH)}),
    #     dataset_name="raw",
    # )
    # pipeline.run(your_api_source())
