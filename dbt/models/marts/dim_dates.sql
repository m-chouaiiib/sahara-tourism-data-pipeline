-- Dimension des dates (Gold).
-- Grain : une ligne par jour, du 2026-01-01 au 2026-12-31 (365 jours).
-- Les noms de mois et de jours sont en francais, ecrits en dur (CASE) :
-- ils ne dependent pas de la langue du serveur PostgreSQL.

with jours as (
    select generate_series(date '2026-01-01', date '2026-12-31', interval '1 day')::date as date_key
)
select
    date_key,
    extract(year from date_key)::int as annee,
    extract(month from date_key)::int as mois,
    case extract(month from date_key)::int
        when 1 then 'janvier'
        when 2 then 'fevrier'
        when 3 then 'mars'
        when 4 then 'avril'
        when 5 then 'mai'
        when 6 then 'juin'
        when 7 then 'juillet'
        when 8 then 'aout'
        when 9 then 'septembre'
        when 10 then 'octobre'
        when 11 then 'novembre'
        when 12 then 'decembre'
    end as mois_nom,
    extract(day from date_key)::int as jour,
    -- Jour de semaine ISO : 1 = lundi, 7 = dimanche.
    extract(isodow from date_key)::int as jour_semaine,
    case extract(isodow from date_key)::int
        when 1 then 'lundi'
        when 2 then 'mardi'
        when 3 then 'mercredi'
        when 4 then 'jeudi'
        when 5 then 'vendredi'
        when 6 then 'samedi'
        when 7 then 'dimanche'
    end as jour_semaine_nom,
    extract(quarter from date_key)::int as trimestre,
    extract(isodow from date_key)::int in (6, 7) as est_weekend
from jours
