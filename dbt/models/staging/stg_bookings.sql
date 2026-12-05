-- Staging des reservations (Silver).
-- Source : bronze.raw_bookings, 10 000 lignes, 0 valeur nulle.
-- Ici on nettoie seulement : on enleve les espaces et on fixe les types.
-- Aucune regle metier ici, elle est dans les marts.

select
    booking_id,
    date_reservation,
    date_depart,
    -- Le nom du circuit sert de cle de jointure vers dim_circuits.
    trim(circuit) as circuit,
    duree_jours,
    nb_voyageurs,
    prix_par_personne_eur,
    montant_total_eur,
    -- Valeurs stockees sans accent dans la source : Confirmee, Annulee.
    trim(statut) as statut,
    trim(canal) as canal,
    trim(nationalite_client) as nationalite_client,
    trim(prenom_client) as prenom_client,
    trim(nom_client) as nom_client
from {{ source('bronze', 'raw_bookings') }}
