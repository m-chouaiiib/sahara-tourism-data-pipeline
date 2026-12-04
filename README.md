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

## Project structure

```
sahara-tourism-data-pipeline/
├── scripts/
│   ├── generate_bookings.py   # Step 1: synthetic bookings (Faker)
│   └── fetch_weather.py       # Step 2: Open-Meteo weather history
├── data/raw/                  # Generated files (gitignored)
├── dbt/                       # Step 3: dbt models (Silver & Gold)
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
