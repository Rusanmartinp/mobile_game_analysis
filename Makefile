.PHONY: install test lint format init-db ingest report dashboard
install:
	pip install -r requirements.txt
	pip install -e ".[dev]"
test:
	pytest
lint:
	ruff check .
format:
	ruff format .
init-db:
	python -m mobile_game_analytics.cli init-db
ingest:
	python -m mobile_game_analytics.cli ingest --file data/raw/cookie_cats.csv
report:
	python -m mobile_game_analytics.cli report
dashboard:
	streamlit run src/mobile_game_analytics/dashboard/app.py
