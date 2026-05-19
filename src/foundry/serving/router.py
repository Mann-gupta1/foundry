"""A/B traffic router with shadow deployments and rollback."""

from __future__ import annotations

import argparse
import random
import time
from collections import deque
from pathlib import Path
from typing import Any

import httpx
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from foundry.utils.config_loader import load_config

app = FastAPI(title="Foundry A/B Router")
_config: dict[str, Any] = {}
_error_window: deque[float] = deque(maxlen=1000)
_rollback_active = False
_shadow_logs: list[dict[str, Any]] = []


def load_router_config(path: Path) -> dict[str, Any]:
    return load_config(path)


def pick_model() -> str:
    if _rollback_active:
        return "model_a"
    split = _config.get("traffic_split", {"model_a": 0.9, "model_b": 0.1})
    r = random.random()
    cumulative = 0.0
    for model, weight in split.items():
        cumulative += weight
        if r <= cumulative:
            return str(model)
    return str(next(iter(split.keys())))


async def forward(model: str, body: dict[str, Any]) -> dict[str, Any]:
    backends = _config.get("backends", {})
    url = backends.get(model, "http://127.0.0.1:8000")
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(f"{url}/generate", json=body)
        data: dict[str, Any] = resp.json()
        return data


async def shadow_forward(model: str, body: dict[str, Any]) -> None:
    backends = _config.get("backends", {})
    url = backends.get(model)
    if not url:
        return
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(f"{url}/generate", json=body)
            _shadow_logs.append({"model": model, "response": resp.json(), "ts": time.time()})
    except Exception as e:
        _shadow_logs.append({"model": model, "error": str(e), "ts": time.time()})


def record_error() -> None:
    _error_window.append(time.time())
    window = _config.get("rollback", {}).get("window_seconds", 60)
    threshold = _config.get("rollback", {}).get("error_rate_spike_threshold", 0.05)
    cutoff = time.time() - window
    recent = [t for t in _error_window if t > cutoff]
    if len(recent) > 10 and len(recent) / max(len(_error_window), 1) > threshold:
        global _rollback_active
        _rollback_active = True


@app.post("/generate")
async def generate(request: Request) -> JSONResponse:
    body = await request.json()
    model = pick_model()
    try:
        result = await forward(model, body)
        for shadow in _config.get("shadow_models", []):
            await shadow_forward(shadow, body)
        return JSONResponse({"model": model, **result, "rollback": _rollback_active})
    except Exception:
        record_error()
        return JSONResponse(
            {"error": "upstream failed", "rollback": _rollback_active}, status_code=502
        )


@app.get("/config")
async def get_config() -> dict[str, Any]:
    return _config


@app.patch("/config")
async def patch_config(request: Request) -> dict[str, Any]:
    import os

    import yaml

    global _config
    patch = await request.json()
    _config.update(patch)
    path = Path(os.environ.get("ROUTER_CONFIG_PATH", "config/router.yaml"))
    path.write_text(yaml.safe_dump(_config, sort_keys=False), encoding="utf-8")
    return _config


@app.post("/rollback/reset")
async def reset_rollback() -> dict[str, bool]:
    global _rollback_active
    _rollback_active = False
    return {"rollback_active": False}


@app.get("/shadow/logs")
async def shadow_logs() -> list[dict[str, Any]]:
    return _shadow_logs[-50:]


def main() -> None:
    import os

    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("config/router.yaml"))
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()

    global _config
    _config = load_router_config(args.config)
    os.environ["ROUTER_CONFIG_PATH"] = str(args.config)
    uvicorn.run(app, host="0.0.0.0", port=args.port)


if __name__ == "__main__":
    main()
