# Génère 10 000 réservations synthétiques pour le projet Sahara Tourism.
# Les données sont fausses (Faker) : aucun vrai client d'Empreinte du Désert.
# Usage : python scripts/generate_bookings.py
# Sortie : data/raw/bookings.csv

import csv
import random
from datetime import date, timedelta
from pathlib import Path

from faker import Faker

# Graine fixe : on obtient toujours le même fichier. C'est la reproductibilité.
random.seed(42)
fake = Faker("fr_FR")
Faker.seed(42)

# Les circuits viennent de l'agence. Les prix sont des exemples :
# Mohamed ajuste les tarifs avec ses vrais prix dans ce dictionnaire.
CIRCUITS = [
    {"circuit": "Erg Chegaga 3 jours - 4x4 et bivouac", "duree_jours": 3, "prix_eur": 280},
    {"circuit": "Erg Lihoudi 2 jours - meharee et bivouac", "duree_jours": 2, "prix_eur": 190},
    {"circuit": "Vallee du Draa 1 jour - 4x4", "duree_jours": 1, "prix_eur": 90},
    {"circuit": "Boucle Erg Zahar et Smar 5 jours - trek", "duree_jours": 5, "prix_eur": 420},
    {"circuit": "Meharee au coucher du soleil - demi-journee", "duree_jours": 0, "prix_eur": 60},
    {"circuit": "Transfert prive M'Hamid - Marrakech", "duree_jours": 1, "prix_eur": 120},
]

# Saison du désert : haute saison d'octobre à avril, creux en été.
POIDS_MOIS = {1: 8, 2: 9, 3: 10, 4: 9, 5: 6, 6: 3, 7: 2, 8: 3, 9: 6, 10: 11, 11: 12, 12: 10}
MOIS = list(POIDS_MOIS.keys())
POIDS = list(POIDS_MOIS.values())

NATIONALITES = [
    ("France", 35), ("Allemagne", 12), ("Royaume-Uni", 10), ("Espagne", 8),
    ("Italie", 7), ("Etats-Unis", 8), ("Pays-Bas", 5), ("Belgique", 5),
    ("Maroc", 5), ("Autre", 5),
]
PAYS = [n for n, _ in NATIONALITES]
POIDS_PAYS = [p for _, p in NATIONALITES]

CANAUX = ["site web", "WhatsApp", "agence partenaire", "telephone"]
POIDS_CANAUX = [45, 30, 15, 10]

STATUTS = ["Confirmee", "Annulee", "En attente"]
POIDS_STATUTS = [88, 8, 4]

NB_RESA = 10_000
ANNEE = 2026


def tire_date_depart():
    """Une date de départ en 2026, avec la saisonnalité du désert."""
    mois = random.choices(MOIS, weights=POIDS, k=1)[0]
    jour = random.randint(1, 28)
    return date(ANNEE, mois, jour)


def genere_une_reservation(i):
    circuit = random.choice(CIRCUITS)
    depart = tire_date_depart()
    # Réservation faite entre 5 et 90 jours avant le départ.
    reservation = depart - timedelta(days=random.randint(5, 90))
    nb = random.choices([1, 2, 2, 2, 3, 4, 5, 6, 8], k=1)[0]
    statut = random.choices(STATUTS, weights=POIDS_STATUTS, k=1)[0]
    return {
        "booking_id": f"BKG-{i:05d}",
        "date_reservation": reservation.isoformat(),
        "date_depart": depart.isoformat(),
        "circuit": circuit["circuit"],
        "duree_jours": circuit["duree_jours"],
        "nb_voyageurs": nb,
        "prix_par_personne_eur": circuit["prix_eur"],
        "montant_total_eur": nb * circuit["prix_eur"],
        "statut": statut,
        "canal": random.choices(CANAUX, weights=POIDS_CANAUX, k=1)[0],
        "nationalite_client": random.choices(PAYS, weights=POIDS_PAYS, k=1)[0],
        "prenom_client": fake.first_name(),
        "nom_client": fake.last_name(),
    }


def main():
    lignes = [genere_une_reservation(i) for i in range(1, NB_RESA + 1)]
    sortie = Path(__file__).resolve().parents[1] / "data" / "raw" / "bookings.csv"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with open(sortie, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(lignes[0].keys()))
        writer.writeheader()
        writer.writerows(lignes)

    # Petits contrôles de qualité : on vérifie ce qu'on vient de produire.
    assert len(lignes) == NB_RESA
    assert all(l["date_reservation"] < l["date_depart"] for l in lignes)
    assert all(l["montant_total_eur"] == l["nb_voyageurs"] * l["prix_par_personne_eur"] for l in lignes)

    confirmees = [l for l in lignes if l["statut"] == "Confirmee"]
    ca = sum(l["montant_total_eur"] for l in confirmees)
    print(f"Fichier cree : {sortie}")
    print(f"Reservations : {len(lignes)}")
    print(f"Confirmees : {len(confirmees)} | Annulees : {sum(1 for l in lignes if l['statut'] == 'Annulee')} | En attente : {sum(1 for l in lignes if l['statut'] == 'En attente')}")
    print(f"Chiffre d'affaires confirme : {ca:,} EUR".replace(",", " "))
    print(f"Periode des departs : {min(l['date_depart'] for l in lignes)} -> {max(l['date_depart'] for l in lignes)}")


if __name__ == "__main__":
    main()
