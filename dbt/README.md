# dbt — Silver et Gold (etape 4)

Ce dossier transforme les tables Bronze en schema en etoile, avec dbt Core.

## Ce qui est construit

- **Silver** (`staging`, vues) : `stg_bookings`, `stg_weather`.
  On nettoie seulement : espaces enleves, types fixes. Aucune regle metier.
- **Gold** (`marts`, tables) : `dim_circuits`, `dim_dates`, `dim_weather`,
  `fct_reservations`. C'est le schema en etoile pour l'analyse et Power BI.

La table de faits garde les 10 000 reservations, tous statuts.
Le chiffre d'affaires se calcule sur `montant_confirme_eur`
(montant total si Confirmee, 0 sinon).

## Lancer dbt

Il faut d'abord la couche Bronze (etape 3) : voir le README du projet,
`docker compose up -d` puis `python scripts/load_bronze.py`.

```bash
cd dbt
pip install -r requirements.txt
cp profiles.example.yml profiles.yml
dbt build
```

`dbt build` cree les modeles et lance les tests.
Les modeles arrivent dans les schemas `sahara_staging` et `sahara_marts`
(dbt ajoute le nom du dossier au schema de base).

## Ce qu'on doit obtenir

| Modele | Lignes attendues |
| --- | --- |
| stg_bookings | 10 000 |
| stg_weather | 337 |
| dim_circuits | 6 |
| dim_dates | 365 |
| dim_weather | 337 |
| fct_reservations | 10 000 |

Tous les tests doivent passer.

## Deux choses a savoir

- La meteo s'arrete au 2026-12-03. Les departs du 2026-12-04 au 2026-12-28
  n'ont pas de meteo : la jointure vers `dim_weather` donne NULL.
  Pour completer, relancer `python scripts/fetch_weather.py` plus tard,
  puis `python scripts/load_bronze.py` et `dbt build`.
- `profiles.yml` contient le mot de passe : il n'est jamais pousse sur GitHub.
