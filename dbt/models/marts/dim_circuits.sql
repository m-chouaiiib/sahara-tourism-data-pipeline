-- Dimension des circuits (Gold).
-- Grain : une ligne par circuit (6 circuits).
-- circuit_id est une cle simple (1 a 6, par ordre alphabetique).
-- Elle est recalculee a chaque build : elle reste stable tant que la
-- liste des 6 circuits ne change pas.
-- Note : la meharee a duree_jours = 0, c'est une demi-journee.

select
    row_number() over (order by circuit) as circuit_id,
    circuit as circuit_nom,
    -- Un seul couple (duree, prix) par circuit dans la source, verifie.
    max(duree_jours) as duree_jours,
    max(prix_par_personne_eur) as prix_par_personne_eur
from {{ ref('stg_bookings') }}
group by circuit
