"""Tests for A/B router traffic split logic."""

from pathlib import Path

import pytest

from foundry.serving.router import load_router_config


@pytest.fixture
def config():
    import foundry.serving.router as router_mod

    router_mod._config = load_router_config(Path("config/router.yaml"))
    router_mod._rollback_active = False
    return router_mod._config


def test_pick_model_returns_valid_model(config):
    import foundry.serving.router as router_mod

    models = set(config["traffic_split"].keys())
    for _ in range(50):
        assert router_mod.pick_model() in models
