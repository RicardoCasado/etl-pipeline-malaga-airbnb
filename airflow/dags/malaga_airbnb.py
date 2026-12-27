from datetime import datetime, timezone
from pathlib import Path

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROJECT_DIR = str(Path(__file__).resolve().parents[2])
PIPELINE_BIN = "${AIRBNB_PIPELINE_VENV:?Set AIRBNB_PIPELINE_VENV}/bin"

with DAG(
    dag_id="malaga_airbnb",
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args={"cwd": PROJECT_DIR, "skip_on_exit_code": None},
) as dag:
    load_raw = BashOperator(
        task_id="load_raw",
        bash_command=f'"{PIPELINE_BIN}/python" -m src.load',
    )
    validate_raw = BashOperator(
        task_id="validate_raw",
        bash_command=f'"{PIPELINE_BIN}/python" -m src.validate',
    )
    build_dbt = BashOperator(
        task_id="build_dbt",
        bash_command=(
            f'"{PIPELINE_BIN}/dbt" build --project-dir dbt --profiles-dir dbt '
            '--select +mart_neighbourhood_monthly_availability'
        ),
    )

    load_raw >> validate_raw >> build_dbt
