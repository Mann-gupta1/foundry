"""Tests for router endpoints + traffic split distribution."""

from collections import Counter
from pathlib import Path

from fastapi.testclient import TestClient

import foundry.serving.router as router_mod


def _setup_config() -> None:
    router_mod._config = router_mod.load_router_config(Path("config/router.yaml"))
    router_mod._rollback_active = False
    router_mod._shadow_logs = []
    router_mod._error_window.clear()


def test_pick_model_distribution_matches_split() -> None:
    _setup_config()
    counts = Counter(router_mod.pick_model() for _ in range(2000))
    total = sum(counts.values())
    a_ratio = counts["model_a"] / total
    assert 0.85 <= a_ratio <= 0.95


def test_rollback_pins_to_model_a() -> None:
    _setup_config()
    router_mod._rollback_active = True
    assert {router_mod.pick_model() for _ in range(50)} == {"model_a"}


def test_get_config_endpoint() -> None:
    _setup_config()
    client = TestClient(router_mod.app)
    r = client.get("/config")
    assert r.status_code == 200
    assert "traffic_split" in r.json()


def test_patch_config_updates_split(tmp_path: Path, monkeypatch) -> None:
    _setup_config()
    cfg_path = tmp_path / "router.yaml"
    cfg_path.write_text("traffic_split:\n  model_a: 0.9\n  model_b: 0.1\n")
    monkeypatch.setenv("ROUTER_CONFIG_PATH", str(cfg_path))

    client = TestClient(router_mod.app)
    r = client.patch("/config", json={"traffic_split": {"model_a": 0.5, "model_b": 0.5}})
    assert r.status_code == 200
    assert router_mod._config["traffic_split"]["model_a"] == 0.5


def test_rollback_reset_endpoint() -> None:
    _setup_config()
    router_mod._rollback_active = True
    client = TestClient(router_mod.app)
    r = client.post("/rollback/reset")
    assert r.status_code == 200
    assert r.json()["rollback_active"] is False
    assert router_mod._rollback_active is False


def test_shadow_logs_endpoint() -> None:
    _setup_config()
    router_mod._shadow_logs = [{"model": "m", "ts": 1.0}]
    client = TestClient(router_mod.app)
    r = client.get("/shadow/logs")
    assert r.status_code == 200
    assert len(r.json()) == 1
