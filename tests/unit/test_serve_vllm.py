"""Tests for the vLLM-compatible FastAPI server (mock mode)."""

from fastapi.testclient import TestClient

import foundry.serving.serve_vllm as svm


def test_health_endpoint() -> None:
    svm._mock = True
    client = TestClient(svm.app)
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_generate_returns_mock_text() -> None:
    svm._mock = True
    client = TestClient(svm.app)
    r = client.post("/generate", json={"prompt": "Hello", "max_tokens": 16})
    assert r.status_code == 200
    body = r.json()
    assert body["mock"] is True
    assert "Hello"[:5] in body["text"] or body["text"]


def test_generate_streaming() -> None:
    svm._mock = True
    client = TestClient(svm.app)
    with client.stream(
        "POST", "/generate", json={"prompt": "stream me", "stream": True, "max_tokens": 8}
    ) as r:
        assert r.status_code == 200
        chunks = list(r.iter_text())
        joined = "".join(chunks)
        assert "data:" in joined
        assert "[DONE]" in joined


def test_metrics_endpoint_exposes_prometheus() -> None:
    svm._mock = True
    client = TestClient(svm.app)
    client.post("/generate", json={"prompt": "x"})
    r = client.get("/metrics")
    assert r.status_code == 200
    assert "foundry_requests_total" in r.text
