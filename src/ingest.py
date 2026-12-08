"""Download AED exchange rates from Frankfurter and load them into DuckDB."""

import datetime as dt
import os
from pathlib import Path

import duckdb
import requests

API_URL = "https://api.frankfurter.dev/v2/rates"
BASE = "AED"
QUOTES = ["USD", "INR", "EUR", "GBP"]
BACKFILL_DAYS = 730
DEFAULT_DB = Path(__file__).resolve().parents[1] / "data" / "aed.duckdb"


def fetch_rates(start: dt.date, end: dt.date) -> list[dict]:
    """Call the API and return one record per date and currency."""
    params = {
        "base": BASE,
        "quotes": ",".join(QUOTES),
        "from": start.isoformat(),
        "to": end.isoformat(),
    }
    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def to_rows(records: list[dict]) -> list[tuple]:
    """Validate API records and turn them into database rows."""
    if not records:
        raise ValueError("The API returned no data")
    rows = [(r["date"], r["base"], r["quote"], float(r["rate"])) for r in records]
    missing = set(QUOTES) - {row[2] for row in rows}
    if missing:
        raise ValueError(f"Missing currencies: {sorted(missing)}")
    return rows


def load(rows: list[tuple], db_path: Path) -> int:
    """Replace the raw table with the downloaded rows. Safe to run repeatedly."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    loaded_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    with duckdb.connect(str(db_path)) as con:
        con.execute("create schema if not exists raw")
        con.execute(
            "create or replace table raw.fx_rates ("
            "rate_date date, base_currency varchar, quote_currency varchar, "
            "rate double, loaded_at timestamp)"
        )
        con.executemany(
            "insert into raw.fx_rates values (?, ?, ?, ?, ?)",
            [(*row, loaded_at) for row in rows],
        )
        return con.execute("select count(*) from raw.fx_rates").fetchone()[0]


def main() -> None:
    db_path = Path(os.getenv("DUCKDB_PATH", DEFAULT_DB))
    end = dt.datetime.now(dt.UTC).date()
    start = end - dt.timedelta(days=BACKFILL_DAYS)
    count = load(to_rows(fetch_rates(start, end)), db_path)
    print(f"Loaded {count} rows ({start} to {end}) into {db_path}")


if __name__ == "__main__":
    main()
