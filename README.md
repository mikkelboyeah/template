# Template Analytics

A minimal, modern analytics template powered by **dlt**, **dbt**, **DuckDB**, and **uv**.

This repository is designed to be cloned and used as a starting point for any new analytics project. It provides:
- A generic ingestion pipeline template using `dlt`.
- A generic `dbt` project structure (seeds, staging, intermediate, mart) with pre-configured schemas.
- A streamlined developer experience using `uv` for dependency management and `go-task` for running commands locally.
- A GitHub Actions CI/CD workflow testing ingestion and transformation.

## Quickstart

### 1. Bootstrap the project

This project uses `uv` for lightning-fast python dependency management. Ensure you have `uv` installed on your machine (`pip install uv` or `curl -LsSf https://astral.sh/uv/install.sh | sh`).

Run the bootstrap command to install dependencies and the `task` CLI runner:
```bash
task bootstrap
```

*(Note: If you don't have task installed globally, you can run `uv tool install go-task-bin` and `uv sync` directly).*

### 2. Ingest Data

We use `dlt` (Data Load Tool) to easily extract data from APIs and load it into DuckDB. A dummy example pulling from JSONPlaceholder is provided in `src/pipeline`.

```bash
task ingest
```
This will create a DuckDB database at `data/db.duckdb` and load a table `raw_data.users`.

### 3. Transform Data

We use `dbt` to transform the structured raw data into analytical models.

```bash
task transform
```
This runs the dbt models inside the `transform/` folder, creating tables and views across `staging`, `intermediate`, and `mart` schemas inside `data/db.duckdb`.

### 4. Full Load

To run both ingestion and transformation sequentially:
```bash
task full-load
```

### 5. Explore the Data

Launch the built-in DuckDB UI in your browser to inspect the loaded and transformed data:
```bash
task duckdb-ui
```

## Making it your own
1. Modify `src/pipeline/pipeline.py` to point to the actual REST APIs or database sources you need.
2. Edit `pyproject.toml` to change the project name from `template-analytics` to your target project name.
3. Replace the generic dummy models in `transform/models/` and `transform/seeds/` with your own dbt logic.
