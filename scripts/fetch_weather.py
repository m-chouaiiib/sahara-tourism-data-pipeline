# Recupere l'historique meteo quotidien du desert pour le projet Sahara Tourism.
# Source : API gratuite Open-Meteo (archive), sans cle API, sans compte.
# Lieu : M'Hamid El Ghizlane (29.826, -5.722), la ou partent les circuits.
# Usage : python scripts/fetch_weather.py
#         python scripts/fetch_weather.py --start 2026-01-01 --end 2026-12-03
# Sortie : data/raw/weather.csv (une ligne par jour)
#
# Note : l'archive Open-Meteo ne contient que les jours passes.
# Par defaut on s'arrete donc au 2026-12-03 (hier). Les departs de
# fin decembre 2026 n'ont pas encore de meteo : on relancera le script
# plus tard avec --end 2026-12-31 pour completer le fichier.

import argparse
import csv
import json
import urllib.request
from datetime import date
from pathlib import Path

LATITUDE = 29.826
LONGITUDE = -5.722
LIEU = "M'Hamid El Ghizlane"
DEBUT_DEFAUT = "2026-01-01"
FIN_DEFAUT = "2026-12-03"

COLONNES = [
    "date",
    "temperature_max_c",
    "temperature_min_c",
    "temperature_mean_c",
    "precipitation_mm",
    "vent_max_kmh",
]


def recupere_meteo(debut, fin):
    """Appelle l'API Open-Meteo et rend les donnees journalieres."""
    url = (
        "https://archive-api.open-meteo.com/v1/archive"
        f"?latitude={LATITUDE}&longitude={LONGITUDE}"
        f"&start_date={debut}&end_date={fin}"
        "&daily=temperature_2m_max,temperature_2m_min,temperature_2m_mean,"
        "precipitation_sum,wind_speed_10m_max"
        "&timezone=Africa%2FCasablanca"
    )
    with urllib.request.urlopen(url, timeout=60) as reponse:
        donnees = json.load(reponse)
    return donnees["daily"]


def main():
    parser = argparse.ArgumentParser(description="Meteo Open-Meteo pour M'Hamid.")
    parser.add_argument("--start", default=DEBUT_DEFAUT)
    parser.add_argument("--end", default=FIN_DEFAUT)
    args = parser.parse_args()

    debut = date.fromisoformat(args.start)
    fin = date.fromisoformat(args.end)
    journalier = recupere_meteo(args.start, args.end)

    lignes = []
    for i, jour in enumerate(journalier["time"]):
        lignes.append({
            "date": jour,
            "temperature_max_c": journalier["temperature_2m_max"][i],
            "temperature_min_c": journalier["temperature_2m_min"][i],
            "temperature_mean_c": journalier["temperature_2m_mean"][i],
            "precipitation_mm": journalier["precipitation_sum"][i],
            "vent_max_kmh": journalier["wind_speed_10m_max"][i],
        })

    # Petits controles de qualite : on verifie ce qu'on vient de produire.
    nb_attendu = (fin - debut).days + 1
    assert len(lignes) == nb_attendu, f"{len(lignes)} jours recus, {nb_attendu} attendus"
    assert lignes[0]["date"] == args.start and lignes[-1]["date"] == args.end
    assert all(l["temperature_max_c"] is not None for l in lignes)
    assert all(l["temperature_min_c"] is not None for l in lignes)

    sortie = Path(__file__).resolve().parents[1] / "data" / "raw" / "weather.csv"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with open(sortie, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLONNES)
        writer.writeheader()
        writer.writerows(lignes)

    plus_chaud = max(lignes, key=lambda l: l["temperature_max_c"])
    plus_froid = min(lignes, key=lambda l: l["temperature_min_c"])
    temp_moyenne = sum(l["temperature_mean_c"] for l in lignes) / len(lignes)
    pluie_totale = sum(l["precipitation_mm"] for l in lignes)
    print(f"Fichier cree : {sortie}")
    print(f"Lieu : {LIEU} ({LATITUDE}, {LONGITUDE})")
    print(f"Jours : {len(lignes)} ({lignes[0]['date']} -> {lignes[-1]['date']})")
    print(f"Temperature moyenne : {temp_moyenne:.1f} C")
    print(f"Jour le plus chaud : {plus_chaud['date']} ({plus_chaud['temperature_max_c']} C max)")
    print(f"Jour le plus froid : {plus_froid['date']} ({plus_froid['temperature_min_c']} C min)")
    print(f"Precipitations totales : {pluie_totale:.1f} mm")


if __name__ == "__main__":
    main()
