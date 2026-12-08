import datetime as dt

import duckdb
import pytest

from src import ingest


def sample(quotes=ingest.QUOTES):
    return [{"date": "2026-01-01", "base": "AED", "quote": q, "rate": 1.5} for q in quotes]


def test_to_rows_keeps_every_record():
    rows = ingest.to_rows(sample())
    assert len(rows) == 4
    assert rows[0] == ("2026-01-01", "AED", "USD", 1.5)


def test_to_rows_rejects_empty_response():
    with pytest.raises(ValueError, match="no data"):
        ingest.to_rows([])


def test_to_rows_rejects_missing_currency():
    with pytest.raises(ValueError, match="GBP"):
        ingest.to_rows(sample(["USD", "INR", "EUR"]))


def test_load_can_run_twice_without_duplicates(tmp_path):
    db = tmp_path / "test.duckdb"
    rows = ingest.to_rows(sample())
    ingest.load(rows, db)
    assert ingest.load(rows, db) == 4
    with duckdb.connect(str(db)) as con:
        assert con.execute("select min(rate_date) from raw.fx_rates").fetchone()[0] == dt.date(
            2026, 1, 1
        )


def test_fetch_rates_asks_for_aed(monkeypatch):
    seen = {}

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return sample()

    def fake_get(url, params, timeout):
        seen.update(params)
        return FakeResponse()

    monkeypatch.setattr(ingest.requests, "get", fake_get)
    assert ingest.fetch_rates(dt.date(2026, 1, 1), dt.date(2026, 1, 2)) == sample()
    assert seen["base"] == "AED"
    assert seen["from"] == "2026-01-01"
