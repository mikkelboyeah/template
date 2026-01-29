## Market Insight

This branch strips the repository down to a minimal stack that still surfaces useful market signals by piping [EODHD](https://eodhd.com) daily data into DuckDB with the [dlt REST API helper](https://dlthub.com/docs/tutorial/rest-api) and reshaping it with dbt. Every moving part is managed by `uv`, so reproducing the workflow is repeatable and fast.

### Stack components

- `dlthub[duckdb]` + the dlt REST API helper ingest EOD candles from `https://eodhd.com/api/eod/<symbol>` into `data/market_insight.duckdb`.
- `dbt-duckdb` models the raw payloads into a clean `daily_bars` table that tracks close prices, ranges, and single-day returns per symbol.
- `Taskfile` (powered by `go-task-bin`) keeps the workflow to two commands: `task ingest` to load data and `task transform` to build analytics-ready tables.

### Quick start

1. Install the tooling:
   ```bash
   uv sync
   uv tool install --force go-task-bin
   ```
2. Export an eodhd.com API token (you can start with `DEMO` or `demo5`, which unlock the public demo universe of `AAPL.US, TSLA.US, VTI.US, AMZN.US, BTC-USD, EUR-USD`):
   ```bash
   export EODHD_API_TOKEN=DEMO   # or demo5 / your paid token
   export EODHD_SYMBOLS="AAPL.US,TSLA.US,VTI.US,AMZN.US,BTC-USD,EUR-USD"  # optional override
   ```
3. Run the orchestrated tasks:
   ```bash
   task ingest      # calls uv run market-insight -> dlt loads DuckDB
   task transform   # uv run dbt ... builds analytics/daily_bars
   ```

The CLI defaults mirror EODHD's public demo limits: when `EODHD_API_TOKEN` is unset it falls back to `DEMO` and automatically requests `AAPL.US, TSLA.US, VTI.US, AMZN.US, BTC-USD, EUR-USD`. The DuckDB file lives under `data/market_insight.duckdb`, which dbt reads through the profile in `profiles/profiles.yml`. The resulting `analytics.daily_bars` model aggregates the `market_data.daily_bars` table into a concise snapshot of end-of-day movement for each symbol, making it easy to iterate on downstream insights without needing any external infrastructure.

### Format choice

The pipeline requests `fmt=json` from the `https://eodhd.com/api/eod/<symbol>` endpoint because dlt's REST API source consumes JSON payloads without extra parsing or schema inference work. CSV output would require manual decoding and column typing before loading into DuckDB, so JSON keeps this minimal stack simpler while retaining the same coverage and latency characteristics.

## Momentum strategy + dashboard

The dbt layer now adds two strategy-oriented models:

- `analytics.momentum_strategy`: per-symbol BUY/SELL calls with 20-day momentum/trend filters and the equal-weight allocation applied whenever multiple tickers are in BUY on the same day.
- `analytics.momentum_portfolio`: aggregates those weights into a single return stream with cumulative NAV, daily turnover, and allocation counts.

Run `task transform` (or `uv run dbt run --project-dir transform --profiles-dir profiles`) after each ingestion to refresh the models, then explore them with the Evidence dashboard:

```bash
cd reports
npm install        # first run only
npm run sources    # refresh the Evidence cache from DuckDB
npm run dev        # launches http://localhost:3000 with the momentum dashboard
```

The dashboard (see `reports/pages/index.md`) shows:

- Portfolio-level totals (cumulative + annualized return, daily volatility, average concurrent buys).
- Latest cross-asset BUY/SELL calls so you can see what will be equally weighted today.
- A symbol drill-down with a color-coded line plot (BUY windows are shaded), moving averages, and recent signal history.

Because the page is built directly on top of DuckDB, it reflects whatever tickers were loaded by the ingestion step and honors the equal-share assumption the moment multiple assets trip the BUY filter.
