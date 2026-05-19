"""Weights & Biases experiment logger."""

from __future__ import annotations

import os
from typing import Any


class WandbLogger:
    def __init__(self, project: str, run_name: str, config: dict[str, Any], enabled: bool = True):
        self.enabled = enabled and os.environ.get("WANDB_MODE") != "disabled"
        self.run = None
        if not self.enabled:
            return
        try:
            import wandb

            wandb.init(project=project, name=run_name, config=config, reinit=True)
            self.run = wandb.run
        except Exception:
            self.enabled = False

    def log(self, metrics: dict[str, Any], step: int | None = None) -> None:
        if self.enabled and self.run:
            import wandb

            wandb.log(metrics, step=step)

    def log_samples(self, samples: list[dict[str, str]], step: int) -> None:
        if self.enabled and self.run:
            import wandb

            table = wandb.Table(columns=["instruction", "response"])
            for s in samples:
                table.add_data(s.get("instruction", ""), s.get("response", ""))
            wandb.log({"samples": table}, step=step)

    def finish(self) -> None:
        if self.enabled and self.run:
            import wandb

            wandb.finish()
