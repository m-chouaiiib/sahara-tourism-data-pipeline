# Airflow — orchestration du pipeline (étape 5)

Airflow lance le pipeline tout seul, une fois par jour. Le DAG
`sahara_tourism_pipeline` fait les 4 étapes dans l'ordre :

1. **generate_bookings** — régénère les 10 000 réservations (Faker).
2. **fetch_weather** — récupère la météo jusqu'à la veille (Open-Meteo).
3. **load_bronze** — charge les deux CSV dans PostgreSQL (Bronze).
4. **dbt_build** — reconstruit Silver et Gold avec dbt.

## Avant de démarrer

- Les étapes 1 à 4 doivent être en place, et la base Sahara doit tourner
  (`docker compose up -d` déjà fait pour l'étape 3).
- Créer le profil dbt une fois, dans le dossier `dbt/` :
  `cp dbt/profiles.example.yml dbt/profiles.yml`
  (le DAG réécrit juste l'hôte `localhost` en `db` dans le conteneur,
  le fichier du projet n'est pas touché).

## Démarrer

Depuis la racine du projet, Docker Desktop ouvert :

```bash
docker compose -f docker-compose.yml -f airflow/docker-compose.airflow.yml up -d
```

La première fois, `airflow-init` crée les tables Airflow et le compte
admin, puis s'arrête tout seul. Attendre que le webserver soit prêt
(une ou deux minutes, `pip install` des dépendances au premier démarrage).

Interface : http://localhost:8080 — identifiant `admin`, mot de passe
`admin` (compte local, à changer si un jour ce projet quitte ton PC).

Le DAG est **en pause à la création** : dans l'interface, cliquer sur le
bouton pause du DAG pour l'activer, ou sur le bouton lecture (▶) pour
le lancer tout de suite à la main.

## Arrêter

```bash
docker compose -f docker-compose.yml -f airflow/docker-compose.airflow.yml down
```

Les données restent dans les volumes. Pour réinitialiser Airflow seul
(base de métadonnées + logs, sans toucher aux données Sahara) :

```bash
docker compose -f airflow/docker-compose.airflow.yml down -v
```

Attention : `down -v` avec les deux fichiers effacerait aussi les
données Sahara. Ne pas le faire.

## À savoir honnêtement

Airflow est la pièce la plus lourde du projet : 3 conteneurs
(webserver, scheduler, init) + une base PostgreSQL rien que pour lui.
Le pipeline marche aussi sans lui — les étapes 1 à 4 se lancent à la
main, dans l'ordre, avec les mêmes commandes. Airflow sert juste à ne
plus y penser : il lance tout seul, tous les jours, et montre si une
tâche a raté.
