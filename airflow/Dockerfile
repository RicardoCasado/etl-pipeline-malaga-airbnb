FROM apache/airflow:3.2.2-python3.12

COPY --chown=airflow:0 requirements.txt /tmp/pipeline-requirements.txt
COPY --chown=airflow:0 dbt/requirements.txt /tmp/dbt-requirements.txt

RUN python -m venv /home/airflow/pipeline-venv \
    && /home/airflow/pipeline-venv/bin/python -m pip install --no-cache-dir \
        -r /tmp/pipeline-requirements.txt \
        -r /tmp/dbt-requirements.txt
