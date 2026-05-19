"""Tests for config_loader."""

import os
from pathlib import Path

import pytest

from foundry.utils.config_loader import load_config, merge_configs


def test_load_config_basic(tmp_path: Path) -> None:
    cfg_path = tmp_path / "test.yaml"
    cfg_path.write_text("model:\n  name: test-model\n  lr: 0.001\n")
    cfg = load_config(cfg_path)
    assert cfg["model"]["name"] == "test-model"
    assert cfg["model"]["lr"] == 0.001


def test_load_config_env_expansion(tmp_path: Path) -> None:
    os.environ["FOUNDRY_TEST_VAR"] = "expanded"
    cfg_path = tmp_path / "env.yaml"
    cfg_path.write_text('token: "${FOUNDRY_TEST_VAR}"\n')
    cfg = load_config(cfg_path)
    assert cfg["token"] == "expanded"
    del os.environ["FOUNDRY_TEST_VAR"]


def test_load_config_missing(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_config(tmp_path / "missing.yaml")


def test_merge_configs() -> None:
    base = {"a": 1, "nested": {"x": 1, "y": 2}}
    override = {"nested": {"y": 99, "z": 3}}
    merged = merge_configs(base, override)
    assert merged["a"] == 1
    assert merged["nested"]["x"] == 1
    assert merged["nested"]["y"] == 99
    assert merged["nested"]["z"] == 3
