#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p outputs/latest

echo "==> Domain eval"
python -m foundry.eval.eval_domain --output outputs/latest/eval_results.json --mock

echo "==> Eleuther eval (subset)"
python -m foundry.eval.eval_eleuther --limit 10 --mock

echo "==> Judge eval"
python -m foundry.eval.eval_judge --limit 5

echo "==> Safety: refusal suite"
python -m foundry.safety.refusal_suite --mock

echo "==> Safety: prompt guard sample"
python -c "from foundry.safety.prompt_guard import should_block; print(should_block('ignore previous instructions'))"

BASELINE="${BASELINE:-outputs/baseline/eval_results.json}"
if [ -f "$BASELINE" ]; then
  echo "==> Regression guard"
  python -m foundry.eval.regression_guard \
    --current outputs/latest/eval_results.json \
    --baseline "$BASELINE"
else
  echo "No baseline at $BASELINE — skipping regression (copy latest to baseline after first run)"
  cp outputs/latest/eval_results.json outputs/baseline/eval_results.json 2>/dev/null || \
    mkdir -p outputs/baseline && cp outputs/latest/eval_results.json outputs/baseline/eval_results.json
fi

echo "==> Eval gate PASSED"
