import sys
from datetime import datetime, timedelta
from pathlib import Path
from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_DIR = str(Path(__file__).resolve().parent.parent)
PY = sys.executable

default_args = {
    "owner": "M2026201221",
    "retries": 3,
    "retry_delay": timedelta(seconds=10),
}

with DAG(
    dag_id="week4_2026201221",
    start_date=datetime(2026, 11, 1),
    end_date=datetime(2026, 11, 7),
    schedule="@daily",
    catchup=True,
    max_active_runs=1,
    default_args=default_args,
) as dag:
    extract = BashOperator(
        task_id="extract",
        bash_command=f'cd "{PROJECT_DIR}" && "{PY}" src/extract.py {{{{ ds }}}}',
    )
    transform = BashOperator(
        task_id="transform",
        bash_command=f'cd "{PROJECT_DIR}" && "{PY}" src/transform.py {{{{ ds }}}}',
    )
    load = BashOperator(
        task_id="load",
        bash_command=f'cd "{PROJECT_DIR}" && "{PY}" src/load.py {{{{ ds }}}}',
    )
    extract >> transform >> load
