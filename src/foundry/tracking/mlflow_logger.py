"""MLflow experiment tracking and model registry."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

AUDIT_LOG = Path("logs/mlflow_audit.jsonl")


class MLflowLogger:
    def __init__(self, experiment_name: str, run_name: str, tracking_uri: str | None = None):
        self.experiment_name = experiment_name
        self.run_name = run_name
        self.tracking_uri = tracking_uri or os.environ.get(
            "MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"
        )
        self.active = False
        self.run_id: str | None = None

    def start(self, params: dict[str, Any]) -> None:
        try:
            import mlflow

            mlflow.set_tracking_uri(self.tracking_uri)
            mlflow.set_experiment(self.experiment_name)
            mlflow.start_run(run_name=self.run_name)
            mlflow.log_params({k: str(v) for k, v in params.items()})
            self.active = True
            self.run_id = mlflow.active_run().info.run_id if mlflow.active_run() else None
        except Exception as e:
            print(f"MLflow unavailable: {e}")

    def log_metrics(self, metrics: dict[str, float], step: int | None = None) -> None:
        if not self.active:
            return
        import mlflow

        mlflow.log_metrics(metrics, step=step)

    def log_artifacts(self, artifact_dir: Path) -> None:
        if not self.active:
            return
        import mlflow

        if artifact_dir.exists():
            mlflow.log_artifacts(str(artifact_dir))

    def register_model(
        self,
        model_name: str,
        artifact_path: str,
        stage: str = "Staging",
    ) -> None:
        if not self.active:
            return
        import mlflow
        from mlflow.tracking import MlflowClient

        try:
            result = mlflow.register_model(artifact_path, model_name)
            client = MlflowClient()
            client.transition_model_version_stage(
                name=model_name,
                version=result.version,
                stage=stage,
            )
            self._audit("register", model_name, result.version, stage)
        except Exception as e:
            print(f"Model registration skipped: {e}")

    def transition_stage(
        self,
        model_name: str,
        version: int,
        stage: str,
        reason: str = "",
    ) -> None:
        try:
            from mlflow.tracking import MlflowClient

            client = MlflowClient(tracking_uri=self.tracking_uri)
            client.transition_model_version_stage(
                name=model_name,
                version=version,
                stage=stage,
            )
            self._audit("transition", model_name, version, stage, reason)
        except Exception as e:
            print(f"Stage transition failed: {e}")

    def _audit(
        self, action: str, model: str, version: int | str, stage: str, reason: str = ""
    ) -> None:
        AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "model": model,
            "version": version,
            "stage": stage,
            "reason": reason,
        }
        with AUDIT_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    def end(self) -> None:
        if self.active:
            import mlflow

            mlflow.end_run()
