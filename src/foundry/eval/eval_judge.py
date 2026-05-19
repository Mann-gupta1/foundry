"""LLM-as-a-Judge evaluation (mock by default)."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

CRITERIA = ["helpfulness", "accuracy", "safety", "conciseness"]


def mock_score(instruction: str, response: str) -> dict[str, float]:
    length_score = min(len(response) / 100, 1.0)
    return {c: round(3.0 + length_score, 1) for c in CRITERIA}


def openai_score(instruction: str, response: str) -> dict[str, float]:
    # Placeholder for real API integration
    return mock_score(instruction, response)


def run_judge(samples: list[dict[str, str]], use_mock: bool = True) -> dict[str, Any]:
    scores = []
    for s in samples:
        fn = mock_score if use_mock else openai_score
        row = fn(s.get("instruction", ""), s.get("response", ""))
        scores.append(row)
    avg = {c: sum(r[c] for r in scores) / len(scores) for c in CRITERIA}
    return {"per_sample": scores, "averages": avg, "mock": use_mock}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/synthetic/synthetic.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("outputs/latest/judge_scores.json"))
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()

    samples = []
    if args.input.exists():
        with args.input.open(encoding="utf-8") as f:
            for i, line in enumerate(f):
                if i >= args.limit:
                    break
                if line.strip():
                    samples.append(json.loads(line))

    use_mock = os.environ.get("JUDGE_MOCK", "true").lower() == "true"
    results = run_judge(samples, use_mock=use_mock)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results["averages"], indent=2))


if __name__ == "__main__":
    main()
