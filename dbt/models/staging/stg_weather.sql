-- Staging de la meteo (Silver).
-- Source : bronze.raw_weather, 337 jours (2026-01-01 au 2026-12-03), 0 valeur nulle.
-- Ici on nettoie seulement : on fixe les types, on ne change rien d'autre.

select
    date as date_meteo,
    temperature_max_c,
    temperature_min_c,
    temperature_mean_c,
    precipitation_mm,
    vent_max_kmh
from {{ source('bronze', 'raw_weather') }}
