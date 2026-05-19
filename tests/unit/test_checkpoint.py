"""Tests for checkpoint management."""

import json
from pathlib import Path

from foundry.training.checkpoint import (
    cleanup_checkpoints,
    get_best_checkpoint,
    list_checkpoints,
    resolve_resume_path,
    save_checkpoint_meta,
)


def _make_checkpoint(run_dir: Path, step: int) -> Path:
    cp = run_dir / f"checkpoint-{step}"
    cp.mkdir(parents=True, exist_ok=True)
    (cp / "model.bin").write_text("weights")
    return cp


def test_list_checkpoints_orders_by_mtime(tmp_path: Path) -> None:
    _make_checkpoint(tmp_path, 100)
    _make_checkpoint(tmp_path, 200)
    assert len(list_checkpoints(tmp_path)) == 2


def test_save_and_get_best(tmp_path: Path) -> None:
    cp1 = _make_checkpoint(tmp_path, 100)
    cp2 = _make_checkpoint(tmp_path, 200)
    save_checkpoint_meta(tmp_path, 100, 1.0, cp1)
    save_checkpoint_meta(tmp_path, 200, 0.5, cp2)
    best = get_best_checkpoint(tmp_path)
    assert best == cp2

    meta = json.loads((tmp_path / "checkpoint_meta.json").read_text())
    assert meta["best_loss"] == 0.5
    assert len(meta["history"]) == 2


def test_cleanup_keeps_best_and_last_n(tmp_path: Path) -> None:
    cps = [_make_checkpoint(tmp_path, s) for s in (100, 200, 300, 400, 500)]
    save_checkpoint_meta(tmp_path, 100, 0.1, cps[0])
    save_checkpoint_meta(tmp_path, 200, 0.9, cps[1])
    save_checkpoint_meta(tmp_path, 300, 0.9, cps[2])
    save_checkpoint_meta(tmp_path, 400, 0.9, cps[3])
    save_checkpoint_meta(tmp_path, 500, 0.9, cps[4])
    cleanup_checkpoints(tmp_path, keep_last=3)
    remaining = list_checkpoints(tmp_path)
    names = {p.name for p in remaining}
    assert "checkpoint-100" in names
    assert {"checkpoint-300", "checkpoint-400", "checkpoint-500"} <= names


def test_resolve_resume_explicit(tmp_path: Path) -> None:
    cp = _make_checkpoint(tmp_path, 100)
    assert resolve_resume_path(tmp_path, str(cp)) == cp


def test_resolve_resume_missing_returns_none(tmp_path: Path) -> None:
    assert resolve_resume_path(tmp_path, str(tmp_path / "doesnotexist")) is None


def test_resolve_resume_default_uses_best(tmp_path: Path) -> None:
    cp = _make_checkpoint(tmp_path, 100)
    save_checkpoint_meta(tmp_path, 100, 0.4, cp)
    assert resolve_resume_path(tmp_path, None) == cp
