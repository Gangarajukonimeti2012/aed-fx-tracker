from pathlib import Path

import duckdb
from streamlit.testing.v1 import AppTest

from src.build_dashboard import ORDER

APP = str(Path(__file__).resolve().parents[1] / "streamlit_app.py")


def make_marts(db_path):
    with duckdb.connect(str(db_path)) as con:
        con.execute("create schema main_marts")
        con.execute(
            "create table main_marts.fct_daily_rates (rate_date date, currency varchar, "
            "rate double, avg_7d double, avg_30d double, daily_change_pct double)"
        )
        con.execute(
            "create table main_marts.fct_monthly_summary (month_start date, currency varchar, "
            "avg_rate double, low_rate double, high_rate double, change_pct double)"
        )
        for code in ORDER:
            con.execute(
                "insert into main_marts.fct_daily_rates values "
                "('2026-01-01', ?, 2.0, 2.0, 2.0, 0.5)",
                [code],
            )
            con.execute(
                "insert into main_marts.fct_monthly_summary values "
                "('2026-01-01', ?, 2.0, 2.0, 2.0, 0.0)",
                [code],
            )


def test_app_shows_rates_and_converts(tmp_path, monkeypatch):
    db = tmp_path / "app.duckdb"
    make_marts(db)  # a new file counts as fresh, so the app does not call the API
    monkeypatch.setenv("DUCKDB_PATH", str(db))

    app = AppTest.from_file(APP, default_timeout=30).run()
    assert not app.exception
    assert not app.error
    assert app.metric[0].label == "AED to INR"

    app.number_input[0].set_value(10.0).run()
    assert app.metric[len(ORDER)].value == "20.00"
