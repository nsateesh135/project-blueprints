"""Experiment tracking. Uses MLflow when installed (uv sync --extra tracking), otherwise a no-op,
so tests and quick local runs don't need a tracking server."""

import contextlib
import os


@contextlib.contextmanager
def run(params: dict):
    try:
        import mlflow
    except ImportError:
        yield None
        return
    mlflow.set_experiment(os.getenv("MLFLOW_EXPERIMENT", "default"))
    with mlflow.start_run() as active:
        mlflow.log_params(
            {"seed": params["seed"], "data_version": params["data"]["version"], **params["model"]["params"]}
        )
        yield active


def log_metrics(metrics: dict) -> None:
    with contextlib.suppress(ImportError):
        import mlflow

        if mlflow.active_run():
            mlflow.log_metrics(metrics)


def register(model_path: str, name: str) -> None:
    """Register the trained model so serving can pull a named version (and roll back to the previous one)."""
    with contextlib.suppress(ImportError):
        import mlflow

        if mlflow.active_run():
            mlflow.log_artifact(model_path, "model")
            mlflow.register_model(f"runs:/{mlflow.active_run().info.run_id}/model", name)
