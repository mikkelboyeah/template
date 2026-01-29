## Summary
- Briefly describe the change and why it’s needed.
- Note the data sources (EODHD via dlt REST API) and where the analytics land (DuckDB + dbt models).
- Call out the Evidence dashboard location and how reviewers can download the build artifact.

## Validation
- [ ] `uv run market-insight`
- [ ] `uv run dbt run --project-dir transform --profiles-dir profiles`
- [ ] `cd reports && npm run sources && npm run build`

## Reviewer tips
- Evidence artifact is attached to the PR workflow run (`Evidence Preview (PR)`). Download `evidence-report` from the run page (Actions tab).
- If you update data/model logic, rerun the Evidence sources before rebuilding.
