-- Dimension meteo (Gold).
-- Grain : une ligne par jour observe (337 jours, 2026-01-01 au 2026-12-03).
-- Les jours du 2026-12-04 au 2026-12-31 n'ont pas de meteo :
-- l'archive Open-Meteo s'arrete au 2026-12-03. Relancer fetch_weather.py
-- plus tard pour completer, puis refaire dbt build.

select
    date_meteo as date_key,
    temperature_max_c,
    temperature_min_c,
    temperature_mean_c,
    precipitation_mm,
    vent_max_kmh
from {{ ref('stg_weather') }}
