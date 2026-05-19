"""Benchmark LoRA vs QLoRA vs DoRA on identical data."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from foundry.training.train_unsloth import train_mock
from foundry.utils.config_loader import load_config

METHODS = [
    ("lora", "config/train_lora.yaml"),
    ("qlora", "config/train_qlora.yaml"),
    ("dora", "config/train_dora.yaml"),
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-steps", type=int, default=30)
    parser.add_argument("--output", type=Path, default=Path("results/peft_comparison.json"))
    args = parser.parse_args()

    results = []
    for method, cfg_path in METHODS:
        cfg = load_config(cfg_path)
        run_dir = Path("results") / f"bench_{method}"
        t0 = time.perf_counter()
        out = train_mock(cfg, run_dir, args.max_steps)
        elapsed = time.perf_counter() - t0
        results.append(
            {
                "method": method,
                "final_loss": out["final_loss"],
                "training_time_sec": round(elapsed, 2),
                "peak_gpu_memory_gb": 0.0,
                "mock": True,
            }
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Benchmark saved to {args.output}")
    for r in results:
        print(f"  {r['method']}: loss={r['final_loss']:.4f} time={r['training_time_sec']}s")


if __name__ == "__main__":
    main()
