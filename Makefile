DBT_PROFILES_DIR := .
export DBT_PROFILES_DIR

VENV_BIN := ../.venv/bin

.PHONY: setup dbt-deps dbt-debug dbt-build dbt-test dbt-run clean dashboard pytest

setup:
	python3 -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt

dbt-deps:
	cd dbt && $(VENV_BIN)/dbt deps --profiles-dir .

dbt-debug:
	cd dbt && $(VENV_BIN)/dbt debug --profiles-dir .

dbt-build:
	cd dbt && $(VENV_BIN)/dbt build --profiles-dir .

dbt-run:
	cd dbt && $(VENV_BIN)/dbt run --profiles-dir .

dbt-test:
	cd dbt && $(VENV_BIN)/dbt test --profiles-dir .

dashboard:
	cd dashboard && $(VENV_BIN)/streamlit run app.py

dashboard-export:
	.venv/bin/python dashboard/export_dashboard.py

presentation-slides:
	.venv/bin/python dashboard/presentation/generate_slides.py

clean:
	rm -f dbt/rentcars.duckdb dbt/rentcars.duckdb.wal rentcars.duckdb rentcars.duckdb.wal dev.duckdb dev.duckdb.wal
	rm -rf dbt/target dbt/dbt_packages dbt/logs

pytest:
	.venv/bin/pytest dashboard/tests/ -v
