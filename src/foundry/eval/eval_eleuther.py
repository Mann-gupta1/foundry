"""lm-evaluation-harness wrapper (subset for Colab T4)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def run_lm_eval(tasks: list[str], limit: int = 10, mock: bool = True) -> dict[str, Any]:
    if mock:
        return {
            task: {"acc": 0.42 + i * 0.01, "limit": limit, "mock": True}
            for i, task in enumerate(tasks)
        }
    try:
        import lm_eval
        from lm_eval.models.huggingface import HFLM

        model = HFLM(pretrained="gpt2")
        results = lm_eval.simple_evaluate(model=model, tasks=tasks, num_fewshot=0, limit=limit)
        out: dict[str, Any] = dict(results.get("results", {}))
        return out
    except Exception as e:
        print(f"lm-eval failed, using mock: {e}")
        return run_lm_eval(tasks, limit, mock=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", nargs="+", default=["mmlu", "truthfulqa_mc", "gsm8k"])
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--output", type=Path, default=Path("outputs/latest/eval_eleuther.json"))
    parser.add_argument("--mock", action="store_true", default=True)
    args = parser.parse_args()
    results = run_lm_eval(args.tasks, args.limit, mock=args.mock)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved to {args.output}")


if __name__ == "__main__":
    main()
