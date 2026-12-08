# AED Currency Tracker

[![CI](https://github.com/Gangarajukonimeti2012/aed-fx-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/Gangarajukonimeti2012/aed-fx-tracker/actions/workflows/ci.yml)
[![Deploy](https://github.com/Gangarajukonimeti2012/aed-fx-tracker/actions/workflows/deploy.yml/badge.svg)](https://github.com/Gangarajukonimeti2012/aed-fx-tracker/actions/workflows/deploy.yml)

**Live dashboard:** https://gangarajukonimeti2012.github.io/aed-fx-tracker/

UAE remittance and treasury teams need to see how the dirham is moving against major
currencies. This pipeline refreshes that view every morning with no manual work.

## Architecture

```mermaid
flowchart LR
  A[Frankfurter API] --> B[Python ingest] --> C[(DuckDB)]
  C --> D[dbt models and tests] --> E[Dashboard builder] --> F[GitHub Pages]
  G[Feature branch] --> H[Pull request + CI] --> I[main] --> F
```

## Run it locally

You need Git, Python 3.12, `make` and an internet connection (rates are downloaded
from the Frankfurter API, no API key needed). The commands below are for macOS and Linux.

1. Clone the repository:

   ```bash
   git clone https://github.com/Gangarajukonimeti2012/aed-fx-tracker.git
   cd aed-fx-tracker
   ```

2. Create and activate a virtual environment:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Check the code and run the unit tests:

   ```bash
   make lint test
   ```

5. Run the pipeline. This downloads the rates, builds and tests the dbt models,
   and writes the dashboard:

   ```bash
   make pipeline
   ```

6. Open the dashboard (on Linux, use `xdg-open` instead of `open`):

   ```bash
   open site/index.html
   ```

The database is saved to `data/aed.duckdb`. To store it somewhere else, set the
`DUCKDB_PATH` environment variable to an absolute path.

## What is in the repo

| Path | Purpose |
|---|---|
| `src/ingest.py` | Downloads two years of rates into DuckDB |
| `dbt/` | Staging and mart models with data tests |
| `src/build_dashboard.py` | Writes the dashboard page |
| `tests/` | Python unit tests |
| `.github/workflows/` | CI, deploy and daily refresh, release |
| `DEVOPS.md` | The DevOps ideas used here |

## Design choices

- **Full reload each run:** two years is only a few thousand rows, so reloading is simple and safe to repeat.
- **No database in Git:** it can always be rebuilt from the source.
- **USD is a data check:** the dirham is pegged, so a moving USD rate means something is wrong.
- **Mid-market rates:** these are reference rates, not what a bank or exchange house will quote.

I am going to watch Avengers: Infinity War.
