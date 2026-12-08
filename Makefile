export DBT_PROFILES_DIR = .

.PHONY: lint test pipeline app

lint:
	ruff check .
	ruff format --check .

test:
	pytest -q

pipeline:
	python -m src.ingest
	cd dbt && dbt build && dbt source freshness
	python -m src.build_dashboard

app:
	streamlit run streamlit_app.py
