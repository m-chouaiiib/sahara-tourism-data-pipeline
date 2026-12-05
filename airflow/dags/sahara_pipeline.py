# DAG Airflow du pipeline Sahara Tourism (etape 5).
# Une fois par jour : regenerer les reservations, recuperer la meteo,
# charger le Bronze, puis reconstruire Silver et Gold avec dbt.
# Les commandes sont exactement celles lancees a la main (etapes 1 a 4).
#
# Pre-requis avant d'activer ce DAG : l'etape 4 (dbt) doit etre en place
# et dbt/profiles.yml cree (voir airflow/README.md).
# Le DAG est en pause a la creation : le depauser dans l'interface
# (http://localhost:8080) ou le declencher a la main avec le bouton lecture.

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

# Chemins dans le conteneur (voir airflow/docker-compose.airflow.yml).
SCRIPTS = "/opt/airflow/scripts"
DBT_DIR = "/opt/airflow/dbt"

default_args = {
    "owner": "mohamed",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="sahara_tourism_pipeline",
    description="Pipeline ELT Sahara Tourism : bookings + meteo -> Bronze -> dbt Silver/Gold",
    default_args=default_args,
    start_date=datetime(2026, 12, 5),
    schedule="@daily",
    catchup=False,
    tags=["sahara", "elt"],
) as dag:

    generate_bookings = BashOperator(
        task_id="generate_bookings",
        # Graine fixe (42) : le fichier regenere est identique a chaque fois.
        bash_command=f"python {SCRIPTS}/generate_bookings.py",
    )

    fetch_weather = BashOperator(
        task_id="fetch_weather",
        # {{ ds }} = la date logique du run (hier pour un run quotidien).
        # L'archive Open-Meteo ne contient que les jours passes.
        bash_command=(
            f"python {SCRIPTS}/fetch_weather.py "
            "--start 2026-01-01 --end {{ ds }}"
        ),
    )

    load_bronze = BashOperator(
        task_id="load_bronze",
        # DATABASE_URL est passe par l'environnement du conteneur
        # (postgresql://sahara:sahara_dev@db:5432/sahara : dans le reseau
        # Docker, la base de donnees s'appelle "db", pas "localhost").
        # Le script recree les deux tables Bronze, il est idempotent.
        bash_command=f"python {SCRIPTS}/load_bronze.py",
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=(
            f"cd {DBT_DIR} && "
            # profiles.yml existe deja ? Sinon on le cree depuis l'exemple.
            "[ -f profiles.yml ] || cp profiles.example.yml profiles.yml && "
            "mkdir -p /tmp/dbt-profiles && "
            # Dans le conteneur, la base s'appelle "db", pas "localhost" :
            # on reecrit juste l'hote du profil, sans toucher au fichier
            # du projet (le dbt lance a la main garde localhost).
            "sed 's/host: localhost/host: db/' profiles.yml "
            "> /tmp/dbt-profiles/profiles.yml && "
            "dbt build --profiles-dir /tmp/dbt-profiles "
            f"--project-dir {DBT_DIR}"
        ),
    )

    generate_bookings >> fetch_weather >> load_bronze >> dbt_build
