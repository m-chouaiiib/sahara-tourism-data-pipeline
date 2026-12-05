# Sahara Tourism Data Pipeline

End-to-end ELT pipeline for a Saharan ecotourism agency, built with 100% synthetic data (Faker) and free public tools. No real customer data.

## What it does

1. **Extract** — `scripts/generate_bookings.py` generates 10,000 realistic bookings (circuits, dates, prices, cancellations) with Faker, and a second script fetches daily desert weather history from the free Open-Meteo API (no key needed).
2. **Load** — raw data lands in PostgreSQL (Bronze layer).
3. **Transform** — dbt Core cleans the data and builds a star schema: `fct_reservations` + `dim_circuits`, `dim_dates`, `dim_weather` (Silver & Gold layers), with automated tests.
4. **Orchestration & BI** — Airflow schedules the daily run; Power BI Desktop shows how weather and seasons affect revenue.

## Quickstart

```bash
pip install -r requirements.txt
python scripts/generate_bookings.py
python scripts/fetch_weather.py
```

Output: `data/raw/bookings.csv` (10,000 rows) and `data/raw/weather.csv` (337 days, 2026-01-01 → 2026-12-03, M'Hamid El Ghizlane). The CSVs are gitignored — only the scripts go to GitHub.

Step 3 — load the raw data into PostgreSQL (Bronze layer):

```bash
cp .env.example .env
docker compose up -d
python scripts/load_bronze.py
```

This creates the schema `bronze` with `raw_bookings` (10,000 rows) and `raw_weather` (337 rows), exactly as they are in the CSVs — no cleaning yet, that is dbt's job in step 4. Check first without touching the database with `python scripts/load_bronze.py --dry-run`. The password in `.env` is for local dev only.

Step 4 — clean the data and build the star schema with dbt (Silver & Gold):

```bash
cd dbt
cp profiles.example.yml profiles.yml
pip install -r requirements.txt
dbt build
```

This creates the staging views and the marts tables: `fct_reservations` (10,000 rows, all statuses kept — confirmed revenue 6,247,260 €) + `dim_circuits` (6), `dim_dates` (365), `dim_weather` (337 days). Expected counts and tests are listed in `dbt/README.md`. The weather stops at 2026-12-03, so departures from 2026-12-04 have no weather yet — that is expected, not an error.

Step 5 — orchestrate the daily run with Airflow:

```bash
docker compose -f docker-compose.yml -f airflow/docker-compose.airflow.yml up -d
```

Airflow runs the DAG `sahara_tourism_pipeline` once a day: regenerate bookings → fetch weather → load Bronze → `dbt build`. Open the UI at http://localhost:8080 (admin / admin), unpause the DAG or trigger it by hand. Details in `airflow/README.md`. Airflow is the heaviest piece — the pipeline also works by hand without it (steps 1 to 4).

## Project structure

```
sahara-tourism-data-pipeline/
├── scripts/
│   ├── generate_bookings.py   # Step 1: synthetic bookings (Faker)
│   ├── fetch_weather.py       # Step 2: Open-Meteo weather history
│   └── load_bronze.py         # Step 3: load raw CSVs into PostgreSQL (Bronze)
├── docker-compose.yml         # Step 3: local PostgreSQL 16
├── .env.example               # Step 3: database connection (copy to .env)
├── data/raw/                  # Generated files (gitignored)
├── dbt/                       # Step 4: dbt models (Silver & Gold)
├── airflow/                   # Step 5: Airflow DAG + compose
└── README.md
```

## Roadmap

- [x] Step 1 — Synthetic bookings generator
- [x] Step 2 — Open-Meteo weather fetch
- [ ] Step 3 — Load raw data into PostgreSQL (Bronze)
- [ ] Step 4 — dbt models, star schema + tests (Silver & Gold)
- [ ] Step 5 — Airflow orchestration
- [ ] Step 6 — Power BI dashboard

## Stack

Python, Faker, Open-Meteo, PostgreSQL, dbt Core, Apache Airflow, Power BI Desktop. Total cost: 0.
