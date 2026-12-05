# Charge les donnees brutes dans PostgreSQL, couche Bronze (etape 3).
# Les CSV restent tels quels, sans nettoyage : c'est le role de dbt (etape 4).
# Tables creees : bronze.raw_bookings (10 000 lignes) et bronze.raw_weather (337 jours).
# Le script est idempotent : on peut le relancer, il recree les deux tables.
#
# Usage :
#   docker compose up -d
#   pip install -r requirements.txt
#   python scripts/load_bronze.py
#   python scripts/load_bronze.py --dry-run   (verifie les CSV sans toucher a la base)
#
# Connexion : variable DATABASE_URL, ou par defaut
# postgresql://sahara:sahara_dev@localhost:5432/sahara (voir .env.example).

import argparse
import csv
import os
import sys
from collections import Counter
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
BOOKINGS_CSV = RACINE / "data" / "raw" / "bookings.csv"
WEATHER_CSV = RACINE / "data" / "raw" / "weather.csv"
URL_DEFAUT = "postgresql://sahara:sahara_dev@localhost:5432/sahara"

COLONNES_BOOKINGS = [
    "booking_id", "date_reservation", "date_depart", "circuit",
    "duree_jours", "nb_voyageurs", "prix_par_personne_eur",
    "montant_total_eur", "statut", "canal", "nationalite_client",
    "prenom_client", "nom_client",
]
COLONNES_WEATHER = [
    "date", "temperature_max_c", "temperature_min_c",
    "temperature_mean_c", "precipitation_mm", "vent_max_kmh",
]

DDL = """
CREATE SCHEMA IF NOT EXISTS bronze;

DROP TABLE IF EXISTS bronze.raw_bookings;
CREATE TABLE bronze.raw_bookings (
    booking_id              TEXT PRIMARY KEY,
    date_reservation        DATE NOT NULL,
    date_depart             DATE NOT NULL,
    circuit                 TEXT NOT NULL,
    duree_jours             INTEGER NOT NULL,
    nb_voyageurs            INTEGER NOT NULL,
    prix_par_personne_eur   INTEGER NOT NULL,
    montant_total_eur       INTEGER NOT NULL,
    statut                  TEXT NOT NULL,
    canal                   TEXT NOT NULL,
    nationalite_client      TEXT NOT NULL,
    prenom_client           TEXT NOT NULL,
    nom_client              TEXT NOT NULL
);

DROP TABLE IF EXISTS bronze.raw_weather;
CREATE TABLE bronze.raw_weather (
    date                DATE PRIMARY KEY,
    temperature_max_c   NUMERIC(5, 1) NOT NULL,
    temperature_min_c   NUMERIC(5, 1) NOT NULL,
    temperature_mean_c  NUMERIC(5, 1) NOT NULL,
    precipitation_mm    NUMERIC(5, 1) NOT NULL,
    vent_max_kmh        NUMERIC(5, 1) NOT NULL
);
"""


def _entier(valeur, champ, ligne):
    try:
        return int(valeur)
    except ValueError:
        raise ValueError(f"ligne {ligne} : {champ} = {valeur!r} n'est pas un entier")


def _decimal(valeur, champ, ligne):
    try:
        return float(valeur)
    except ValueError:
        raise ValueError(f"ligne {ligne} : {champ} = {valeur!r} n'est pas un nombre")


def _date(valeur, champ, ligne):
    try:
        return date.fromisoformat(valeur)
    except ValueError:
        raise ValueError(f"ligne {ligne} : {champ} = {valeur!r} n'est pas une date AAAA-MM-JJ")


def valider_csv(chemin, colonnes_attendues):
    """Lit tout le CSV et verifie l'en-tete, les types et les valeurs vides."""
    if not chemin.exists():
        print(f"ERREUR : fichier introuvable : {chemin}")
        print("Genere-le d'abord : python scripts/generate_bookings.py "
              "puis python scripts/fetch_weather.py")
        sys.exit(1)
    with chemin.open(newline="", encoding="utf-8") as f:
        lecteur = csv.DictReader(f)
        if lecteur.fieldnames != colonnes_attendues:
            print(f"ERREUR : {chemin.name} : en-tete inattendu : {lecteur.fieldnames}")
            sys.exit(1)
        lignes = list(lecteur)
    for i, ligne in enumerate(lignes, start=2):
        for champ, valeur in ligne.items():
            if valeur is None or valeur == "":
                print(f"ERREUR : {chemin.name} ligne {i} : {champ} est vide")
                sys.exit(1)
        if "booking_id" in ligne:
            _date(ligne["date_reservation"], "date_reservation", i)
            _date(ligne["date_depart"], "date_depart", i)
            for champ in ("duree_jours", "nb_voyageurs",
                          "prix_par_personne_eur", "montant_total_eur"):
                _entier(ligne[champ], champ, i)
        else:
            _date(ligne["date"], "date", i)
            for champ in ("temperature_max_c", "temperature_min_c",
                          "temperature_mean_c", "precipitation_mm",
                          "vent_max_kmh"):
                _decimal(ligne[champ], champ, i)
    return lignes


def resume(lignes_bookings, lignes_weather):
    departs = [l["date_depart"] for l in lignes_bookings]
    meteos = [l["date"] for l in lignes_weather]
    statuts = Counter(l["statut"] for l in lignes_bookings)
    print(f"Bookings : {len(lignes_bookings)} lignes, "
          f"departs du {min(departs)} au {max(departs)}")
    print("  Statuts : " + ", ".join(f"{k} {v}" for k, v in statuts.items()))
    print(f"Meteo    : {len(lignes_weather)} jours, "
          f"du {min(meteos)} au {max(meteos)}")


def charger(url):
    import psycopg

    lignes_bookings = valider_csv(BOOKINGS_CSV, COLONNES_BOOKINGS)
    lignes_weather = valider_csv(WEATHER_CSV, COLONNES_WEATHER)
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            cur.execute(DDL)
            with open(BOOKINGS_CSV, encoding="utf-8") as f:
                with cur.copy(
                    "COPY bronze.raw_bookings ("
                    + ", ".join(COLONNES_BOOKINGS)
                    + ") FROM STDIN WITH (FORMAT csv, HEADER true)"
                ) as copie:
                    copie.write(f.read())
            with open(WEATHER_CSV, encoding="utf-8") as f:
                with cur.copy(
                    "COPY bronze.raw_weather ("
                    + ", ".join(COLONNES_WEATHER)
                    + ") FROM STDIN WITH (FORMAT csv, HEADER true)"
                ) as copie:
                    copie.write(f.read())
            nb_bookings = cur.execute(
                "SELECT count(*) FROM bronze.raw_bookings").fetchone()[0]
            nb_weather = cur.execute(
                "SELECT count(*) FROM bronze.raw_weather").fetchone()[0]
        conn.commit()
    if nb_bookings != len(lignes_bookings) or nb_weather != len(lignes_weather):
        print(f"ERREUR : compte en base ({nb_bookings} bookings, "
              f"{nb_weather} meteo) different des CSV "
              f"({len(lignes_bookings)}, {len(lignes_weather)})")
        sys.exit(1)
    print("Charge dans bronze :")
    print(f"  bronze.raw_bookings : {nb_bookings} lignes")
    print(f"  bronze.raw_weather  : {nb_weather} lignes")
    resume(lignes_bookings, lignes_weather)


def main():
    parser = argparse.ArgumentParser(
        description="Charge les CSV bruts dans PostgreSQL (couche Bronze).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Verifie les CSV sans toucher a la base.")
    parser.add_argument("--database-url", default=os.environ.get("DATABASE_URL"),
                        help="URL Postgres (defaut : $DATABASE_URL ou locale).")
    args = parser.parse_args()
    if args.dry_run:
        lignes_bookings = valider_csv(BOOKINGS_CSV, COLONNES_BOOKINGS)
        lignes_weather = valider_csv(WEATHER_CSV, COLONNES_WEATHER)
        print("Dry-run OK : les deux CSV sont valides, rien n'a ete charge.")
        resume(lignes_bookings, lignes_weather)
        return
    charger(args.database_url or URL_DEFAUT)


if __name__ == "__main__":
    main()
