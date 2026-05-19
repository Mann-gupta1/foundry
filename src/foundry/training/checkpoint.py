"""Checkpoint management: save, resume, cleanup."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any


def list_checkpoints(run_dir: Path) -> list[Path]:
    if not run_dir.exists():
        return []
    return sorted(run_dir.glob("checkpoint-*"), key=lambda p: p.stat().st_mtime)


def get_best_checkpoint(run_dir: Path) -> Path | None:
    meta_path = run_dir / "checkpoint_meta.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        best = meta.get("best_checkpoint")
        if best and Path(best).exists():
            return Path(best)
    checkpoints = list_checkpoints(run_dir)
    return checkpoints[-1] if checkpoints else None


def save_checkpoint_meta(run_dir: Path, step: int, loss: float, path: Path) -> None:
    meta_path = run_dir / "checkpoint_meta.json"
    meta: dict[str, Any] = {}
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    history = meta.get("history", [])
    history.append({"step": step, "loss": loss, "path": str(path)})
    meta["history"] = history[-10:]
    if loss < meta.get("best_loss", float("inf")):
        meta["best_loss"] = loss
        meta["best_checkpoint"] = str(path)
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")


def cleanup_checkpoints(run_dir: Path, keep_last: int = 3) -> None:
    checkpoints = list_checkpoints(run_dir)
    best = get_best_checkpoint(run_dir)
    to_remove = []
    if len(checkpoints) > keep_last:
        to_remove = checkpoints[:-keep_last]
    for cp in to_remove:
        if best and cp.resolve() == best.resolve():
            continue
        shutil.rmtree(cp, ignore_errors=True)


def resolve_resume_path(run_dir: Path, resume_from: str | None) -> Path | None:
    if resume_from:
        p = Path(resume_from)
        return p if p.exists() else None
    return get_best_checkpoint(run_dir)
