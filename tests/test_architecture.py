import duckdb
import os
import pytest
from pathlib import Path

DB_PATH = Path("data/db.duckdb")

@pytest.fixture(scope="module")
def con():
    """Provides a DuckDB connection for testing."""
    if not DB_PATH.exists():
        pytest.fail(f"Database file not found at {DB_PATH}. Run 'task full-load' first.")
    
    connection = duckdb.connect(str(DB_PATH), read_only=True)
    yield connection
    connection.close()

def get_schemas(con) -> set[str]:
    """Helper to fetch all custom schemas in the database."""
    result = con.execute("SELECT schema_name FROM information_schema.schemata WHERE catalog_name = 'db' AND schema_name NOT IN ('information_schema', 'pg_catalog', 'main')").fetchall()
    return {row[0] for row in result}

def get_tables_in_schema(con, schema_name: str) -> set[str]:
    """Helper to fetch all tables/views in a specific schema."""
    query = f"SELECT table_name FROM information_schema.tables WHERE table_schema = '{schema_name}'"
    result = con.execute(query).fetchall()
    return {row[0] for row in result}

def test_raw_schema_exists(con):
    """Verifies that the dlt ingestion schema 'raw' exists."""
    schemas = get_schemas(con)
    assert 'raw' in schemas, "'raw' schema is missing. Did the ingest run successfully?"

def test_dbt_dev_schemas_exist(con):
    """Verifies that the dbt development schemas (prefixed with z_USER_) exist."""
    schemas = get_schemas(con)
    
    # In dev, schemas are prefixed with z_<username>_
    # We just want to check if any schemas follow this pattern and contain 'staging', 'mart', 'seeds'
    dev_schemas = [s for s in schemas if s.startswith('z_')]
    
    # If the user hasn't run 'task transform' yet, this might be empty, but we expect it to run
    if not dev_schemas:
        pytest.skip("No dev schemas found. Run 'task transform' first.")
        
    # Check if the expected suffixes exist among the dev schemas
    suffixes = [s.split('_', 2)[-1] for s in dev_schemas] # Extracts the part after z_<username>_
    
    assert 'staging' in suffixes, "Dev staging schema is missing."
    assert 'seeds' in suffixes, "Dev seeds schema is missing."
    
    # We should NOT see 'intermediate' because it is materialized as ephemeral
    # And we shouldn't fail if mart is missing unless a model is built there.

def test_dbt_prod_schemas_exist(con):
    """Verifies that the dbt production schemas (unprefixed) exist."""
    schemas = get_schemas(con)
    
    # In prod, we expect exact schema names
    if 'staging' not in schemas and 'seeds' not in schemas:
        pytest.skip("No prod schemas found. Run 'task transform-prod' first.")
        
    assert 'staging' in schemas, "Prod staging schema is missing."
    assert 'seeds' in schemas, "Prod seeds schema is missing."
