# Day 18 – Relational Joins Queries: Food Delivery Tracker

## Objective
Build a repeatable SQL analytics project that creates 30,000 synthetic food-delivery order records and demonstrates INNER, LEFT, RIGHT-equivalent and FULL OUTER-equivalent joins, plus a multi-table aggregation.

## Stack
Python, SQLite, SQL, pytest. SQLite is used as a portable local SQL engine. The same relational concepts apply to MySQL and PostgreSQL, with syntax adjustments where needed.

## Project structure
- `food_delivery_joins.py` – data generation, validation, database build and benchmark
- `sql/schema.sql` – relational schema and constraints
- `sql/queries.sql` – reusable join queries
- `config/settings.json` – record count, seed, database path and repeats
- `tests/` – validation, join and edge-case tests
- `outputs/` – database and run report
- `.github/workflows/ci.yml` – tests, audit and one-command pipeline on each push/PR

## Run on Windows PowerShell
```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
python run.py
pytest -q
pip-audit
```

## Join concepts
- INNER JOIN: only matching rows.
- LEFT JOIN: all rows from left table, matching right-side rows where available.
- RIGHT JOIN equivalent: reverse table order and use LEFT JOIN for portability.
- FULL OUTER JOIN equivalent: combine a left join with unmatched right-side rows using `UNION ALL`.
- Multi-table join: enrich orders with restaurant and delivery-agent context before grouping.

## Benchmark
`run.py` creates 30,000 orders by default and executes each query five times. It records median and minimum query duration, rows returned, database-build duration, and an `EXPLAIN QUERY PLAN` snapshot in `outputs/run_report.json`. Actual times are machine-, cache-, and SQLite-version-dependent. The test dataset is 30,000 orders, not a genuine multi-million-row benchmark.

## Input checks and error handling
The project validates settings and provides reusable record validation for required columns, empty input, duplicate/null order IDs, non-negative order values and delivery durations, and required date/status values. Database constraints and foreign keys add another integrity layer.

## Design notes and trade-offs
- Indexes on customer, restaurant, agent, and date/status keys improve common joins/filter patterns, but add storage and write overhead.
- `UNION ALL` avoids the unnecessary duplicate-elimination cost of `UNION`; the second branch filters only unmatched right-side records.
- RIGHT JOIN is expressed as a reversed LEFT JOIN for portability.
- The FULL OUTER JOIN emulation is portable, but query plans vary by database engine.
- SQLite is suitable for a reproducible local demo; it does not represent distributed multi-million-row warehouse performance.
- Synthetic data has controlled relationships and does not represent actual customer behaviour.
- For a real multi-million-row test, load a production-like anonymized dataset, compare indexed and unindexed runs, warm/cold cache, and record database engine/version and hardware.

## Security check
Run `pip-audit` after installing `requirements-dev.txt`. CI runs it on pushes and pull requests. The audit was not executed while assembling this package; run it in your environment for current advisory results.

## Resume description
Built a SQL-based Food Delivery Tracker analytics pipeline with 30,000 order records using SQLite and Python. Implemented INNER, LEFT, RIGHT-equivalent and FULL OUTER-equivalent joins, multi-table aggregations, indexing, query-plan inspection and benchmark reporting. Added input validation, edge-case tests, configurable settings and GitHub Actions CI.
