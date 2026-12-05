-- Table de faits des reservations (Gold).
-- Grain : une ligne par reservation, TOUS statuts gardes (10 000 lignes).
-- Pourquoi tous les statuts ? Les reservations annulees et en attente sont
-- des vrais evenements metier : le taux d'annulation est une question
-- d'analyse. Le chiffre d'affaires ne compte que les confirmees :
-- c'est la colonne montant_confirme_eur (0 pour les autres statuts).
--
-- Cles : date_depart vers dim_dates, circuit_id vers dim_circuits,
-- date_meteo vers dim_weather. La meteo s'arrete au 2026-12-03 :
-- les departs du 2026-12-04 au 2026-12-28 n'ont pas de meteo,
-- la jointure vers dim_weather donne NULL pour ces lignes.
-- C'est pour ca qu'il n'y a pas de test relationships sur date_meteo
-- (voir models/marts/schema.yml).

select
    b.booking_id,
    b.date_reservation,
    b.date_depart,
    c.circuit_id,
    b.date_depart as date_meteo,
    b.nb_voyageurs,
    b.prix_par_personne_eur,
    b.montant_total_eur,
    case when b.statut = 'Confirmee' then b.montant_total_eur else 0 end as montant_confirme_eur,
    b.statut,
    b.canal,
    b.nationalite_client
    -- prenom_client et nom_client restent dans stg_bookings :
    -- ils ne servent pas a l'analyse.
from {{ ref('stg_bookings') }} as b
left join {{ ref('dim_circuits') }} as c
    on c.circuit_nom = b.circuit
