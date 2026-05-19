#!/usr/bin/env bash
# DeepSpeed ZeRO-3 launch (coded, not run by default)
# Requires: 2x A100, ~$2.40/hr on Lambda Cloud
set -euo pipefail

NUM_GPUS=${NUM_GPUS:-2}
CONFIG=${CONFIG:-config/deepspeed_zero3.json}

echo "DeepSpeed launch (dry-run validation only)"
echo "  GPUs: $NUM_GPUS"
echo "  Config: $CONFIG"

if command -v deepspeed &>/dev/null; then
  deepspeed --num_gpus "$NUM_GPUS" \
    src/foundry/training/train_unsloth.py \
    --config config/train_qlora.yaml \
    --deepspeed "$CONFIG" \
    --help || true
else
  echo "deepspeed not installed. See README for cloud setup."
fi
