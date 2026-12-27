# Local Airflow orchestration

Airflow runs the Málaga Airbnb pipeline on demand. The Docker Desktop container reads the CSVs in the repository's `dataset` directory and connects to the PostgreSQL instance on Windows using `host.docker.internal`.

```mermaid
flowchart TD
    A["Load CSVs into PostgreSQL"] --> B["Validate row counts"]
    B --> C["Build and test dbt models"]
```

With Docker Desktop and PostgreSQL running, place the database credentials in the repository's local `.env` file using `POSTGRES_USER` and `POSTGRES_PASSWORD`. The project defaults to database `malaga_airbnb` and port `5432`. Both can be configured through `POSTGRES_DB` and `POSTGRES_PORT`.

From the repository root, run:

```powershell
docker compose -f compose.airflow.yml config --quiet
docker compose -f compose.airflow.yml up --build -d
docker compose -f compose.airflow.yml logs airflow
```

Open [Airflow](http://localhost:8081) and use the local Airflow login shown during startup. Check the pipeline's database connection and that Airflow can load the DAG:

```powershell
docker compose -f compose.airflow.yml exec airflow /home/airflow/pipeline-venv/bin/dbt debug --project-dir dbt --profiles-dir dbt
docker compose -f compose.airflow.yml exec airflow airflow dags list-import-errors
```

Trigger `malaga_airbnb` from the UI and check that all three tasks succeed. In the `build_dbt` log, look for `PASS=10` and `ERROR=0`.

Stop the local Airflow services with `docker compose -f compose.airflow.yml down`.
