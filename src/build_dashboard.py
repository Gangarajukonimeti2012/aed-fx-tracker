"""Read the dbt marts and write a self-contained dashboard to site/index.html."""

import json
import os
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "src" / "template.html"
ORDER = ["INR", "EUR", "GBP", "USD"]


def collect(db_path: Path) -> dict:
    """Return everything the page needs, grouped by currency."""
    data = {}
    with duckdb.connect(str(db_path), read_only=True) as con:
        for code in ORDER:
            daily = con.execute(
                "select rate_date::varchar, rate, avg_7d, avg_30d, daily_change_pct "
                "from main_marts.fct_daily_rates where currency = ? order by rate_date",
                [code],
            ).fetchall()
            monthly = con.execute(
                "select month_start::varchar, avg_rate, low_rate, high_rate, change_pct "
                "from main_marts.fct_monthly_summary where currency = ? "
                "order by month_start desc limit 12",
                [code],
            ).fetchall()
            data[code] = {"daily": daily, "monthly": monthly}
    return data


def render(data: dict, version: str, template: str) -> str:
    """Put the data and version number into the HTML template."""
    payload = json.dumps(data, separators=(",", ":"))
    return template.replace("__DATA__", payload).replace("__VERSION__", version)


def main() -> None:
    db_path = Path(os.getenv("DUCKDB_PATH", ROOT / "data" / "aed.duckdb"))
    version = (ROOT / "VERSION").read_text().strip()
    page = render(collect(db_path), version, TEMPLATE.read_text())
    out = ROOT / "site" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
