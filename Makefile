# Olist commerce analytics: one command per stage.
SHELL := /bin/bash
PY ?= python3

DBT := dbt build --project-dir warehouse --profiles-dir warehouse
# every recipe loads .env in its own shell, so `make all` works from scratch
ENV = set -a; . ./.env; set +a;

.PHONY: help up env ingest dbt test api dash docs figures export web all clean

help:
	@echo "make up      start a local PostgreSQL (no Docker) and write .env"
	@echo "make ingest  download the 9 CSVs (checksum verified) and load the raw schema"
	@echo "make dbt     build and test every dbt model"
	@echo "make test    run the API and dashboard tests"
	@echo "make docs    regenerate the management report, data quality report and figures"
	@echo "make api     run the FastAPI service on :8000"
	@echo "make dash    run the Streamlit dashboard on :8501"
	@echo "make all     up, ingest, dbt, test, docs"

.env:
	$(PY) scripts/db.py env

up: .env
	@echo "local PostgreSQL ready; connection string is in .env"

env: up

ingest: .env
	$(ENV) $(PY) ingest/download.py --out data/raw
	$(ENV) $(PY) ingest/load_raw.py --raw-dir data/raw

dbt: .env
	$(ENV) $(DBT)

test: .env
	$(ENV) $(PY) -m pytest api/tests tests -q

api: .env
	$(ENV) $(PY) -m uvicorn api.main:app --reload

dash: .env
	$(ENV) $(PY) -m streamlit run dashboard/Overview.py

export: .env
	$(ENV) cd analysis && $(PY) export_json.py

web: export
	cd web && npm install --no-audit --no-fund && npm run build

docs: .env
	$(ENV) cd analysis && $(PY) report_numbers.py && $(PY) data_quality.py && $(PY) figures.py

figures: .env
	$(ENV) cd analysis && $(PY) figures.py

all: up ingest dbt test docs

clean:
	rm -rf warehouse/target warehouse/logs analysis/figures .env
