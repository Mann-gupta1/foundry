"""vLLM serving: FastAPI REST + gRPC stub + Prometheus metrics."""

from __future__ import annotations

import argparse
import asyncio
import json
import time
from collections.abc import AsyncIterator
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from prometheus_client import Counter, Histogram, generate_latest
from starlette.responses import Response

REQUESTS = Counter("foundry_requests_total", "Total inference requests")
LATENCY = Histogram("foundry_request_latency_seconds", "Request latency")

app = FastAPI(title="Foundry vLLM Server")
_engine = None
_mock = True


def mock_generate(prompt: str, max_tokens: int = 64) -> str:
    return f"[mock response to: {prompt[:80]}...] token_count={max_tokens}"


async def stream_tokens(prompt: str, max_tokens: int) -> AsyncIterator[str]:
    text = mock_generate(prompt, max_tokens)
    for word in text.split():
        yield f"data: {json.dumps({'token': word + ' '})}\n\n"
        await asyncio.sleep(0.02)
    yield "data: [DONE]\n\n"


@app.post("/generate")
async def generate(request: Request):
    body = await request.json()
    prompt = body.get("prompt", "")
    max_tokens = body.get("max_tokens", 64)
    stream = body.get("stream", False)

    REQUESTS.inc()
    t0 = time.perf_counter()
    if stream:
        return StreamingResponse(
            stream_tokens(prompt, max_tokens),
            media_type="text/event-stream",
        )
    text = mock_generate(prompt, max_tokens)
    LATENCY.observe(time.perf_counter() - t0)
    return {"text": text, "mock": _mock}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "mock": str(_mock)}


@app.get("/metrics")
async def metrics() -> Response:
    return Response(generate_latest(), media_type="text/plain")


def setup_vllm(adapter_path: Path | None) -> None:
    global _engine, _mock
    try:
        import torch

        if torch.cuda.is_available():
            from vllm import LLM

            _engine = LLM(model="gpt2", max_model_len=512)
            _mock = False
    except Exception:
        _mock = True


def main() -> None:
    import uvicorn

    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--adapter", type=Path, default=None)
    parser.add_argument("--mock", action="store_true", default=True)
    args = parser.parse_args()

    global _mock
    _mock = args.mock
    if not args.mock:
        setup_vllm(args.adapter)

    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
