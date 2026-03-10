"""dlt pipeline template for loading data into DuckDB."""

from __future__ import annotations
from pathlib import Path
import dlt

DUCKDB_PATH = Path("data/db.duckdb")

def load_data() -> None:
    """Initialize the DuckDB database and load dummy data into the raw schema."""
    if not DUCKDB_PATH.exists():
        import sys
        print(f"Error: Database not found at {DUCKDB_PATH}. Please run 'task bootstrap' first.", file=sys.stderr)
        sys.exit(1)
        
    pipeline = dlt.pipeline(
        pipeline_name="template_pipeline",
        destination=dlt.destinations.duckdb(credentials={"database": str(DUCKDB_PATH)}),
        dataset_name="raw",
    )
    
    # Dummy data for validation
    data = [
        {"id": 1, "name": "Alice", "email": "alice@example.com"},
        {"id": 2, "name": "Bob", "email": "bob@example.com"},
    ]
    
    pipeline.run(data, table_name="users")
