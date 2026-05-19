#!/usr/bin/env bash
# Full Foundry pipeline orchestrator: data -> train -> eval -> register -> serve.
# All stages run in mock mode unless you set FOUNDRY_REAL=1.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

REAL="${FOUNDRY_REAL:-0}"
RUN_ID="${FOUNDRY_RUN_ID:-$(date +%Y%m%d_%H%M%S)}"
export FOUNDRY_RUN_ID="$RUN_ID"

mock_flag="--mock"
if [ "$REAL" = "1" ]; then
  mock_flag=""
fi

echo "==> [1/6] Ingest"
python -m foundry.data.ingest --input-dir data/samples --output-dir data/raw

echo "==> [2/6] Quality filter"
python -m foundry.data.filter --input-dir data/raw --output-dir data/processed $mock_flag

echo "==> [3/6] Synthetic generation"
python -m foundry.data.synthesize --input-dir data/processed --output-dir data/synthetic $mock_flag

echo "==> [4/6] Train (QLoRA)"
python -m foundry.training.train_unsloth --config config/train_qlora.yaml --max-steps 50 $mock_flag

echo "==> [5/6] Eval gate"
bash scripts/run_eval_gate.sh || { echo "Eval gate failed — skipping promotion"; exit 1; }

echo "==> [6/6] Serving smoke (mock, foreground 5s)"
python - <<'PY'
import threading, time, httpx, sys
from fastapi.testclient import TestClient
import foundry.serving.serve_vllm as svm
svm._mock = True
with TestClient(svm.app) as client:
    r = client.post("/generate", json={"prompt":"hello pipeline","max_tokens":8})
    print("serve smoke:", r.json())
PY

echo "==> Pipeline complete. Run dir: outputs/$RUN_ID"
