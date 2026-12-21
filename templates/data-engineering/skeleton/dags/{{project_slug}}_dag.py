"""Airflow / Cloud Composer DAG. Delete this folder if you orchestrate with Cloud Scheduler/EventBridge instead."""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.google.cloud.operators.cloud_run import CloudRunExecuteJobOperator

default_args = {
    "owner": "data",
    "retries": 2,
    "retry_delay": timedelta(minutes=10),
    "email_on_failure": True,
}

with DAG(
    dag_id="{{project_slug}}",
    start_date=datetime(2024, 1, 1),
    schedule="0 6 * * *",
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
    tags=["{{project_slug}}"],
) as dag:
    run_pipeline = CloudRunExecuteJobOperator(
        task_id="run_pipeline",
        project_id="{{ var.value.gcp_project }}",
        region="europe-west2",
        job_name="{{project_slug}}",
        overrides={"container_overrides": [{"env": [{"name": "RUN_DATE", "value": "{{ ds }}"}]}]},
    )
