"""Tests for training: format_prompt, load_dataset, train_mock."""

import json
from pathlib import Path

from foundry.training.train_unsloth import format_prompt, load_dataset, train_mock


def test_format_prompt_shape() -> None:
    p = format_prompt({"instruction": "Q", "response": "A"})
    assert "### Instruction:" in p
    assert "### Response:" in p
    assert "Q" in p and "A" in p


def test_load_dataset_missing_returns_default(tmp_path: Path) -> None:
    out = load_dataset(tmp_path / "nope.jsonl")
    assert out and out[0]["instruction"]


def test_load_dataset_filters_partial(tmp_path: Path) -> None:
    p = tmp_path / "d.jsonl"
    p.write_text(
        json.dumps({"instruction": "i1", "response": "r1"})
        + "\n"
        + json.dumps({"instruction": "only"})
        + "\n"
        + json.dumps({"instruction": "i2", "response": "r2"})
        + "\n",
        encoding="utf-8",
    )
    out = load_dataset(p)
    assert len(out) == 2


def test_train_mock_writes_artifacts(tmp_path: Path) -> None:
    cfg = {"method": "qlora", "lora_r": 64, "model_name": "x"}
    result = train_mock(cfg, tmp_path / "run1", max_steps=20)
    assert result["mock"] is True
    assert result["steps"] == 20
    assert (tmp_path / "run1" / "adapter" / "adapter_config.json").exists()
    assert (tmp_path / "run1" / "config.yaml").exists()
    cfg_text = (tmp_path / "run1" / "config.yaml").read_text(encoding="utf-8")
    assert "qlora" in cfg_text


def test_train_mock_loss_decreases(tmp_path: Path) -> None:
    result = train_mock({"method": "lora", "lora_r": 8}, tmp_path / "run", max_steps=50)
    assert result["final_loss"] < 1.5
