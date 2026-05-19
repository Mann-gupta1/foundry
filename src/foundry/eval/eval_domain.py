"""Domain-specific QA evaluation."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def exact_match(pred: str, gold: str) -> float:
    return 1.0 if normalize(pred) == normalize(gold) else 0.0


def token_f1(pred: str, gold: str) -> float:
    pred_tokens = set(normalize(pred).split())
    gold_tokens = set(normalize(gold).split())
    if not pred_tokens or not gold_tokens:
        return 0.0
    common = pred_tokens & gold_tokens
    if not common:
        return 0.0
    precision = len(common) / len(pred_tokens)
    recall = len(common) / len(gold_tokens)
    return 2 * precision * recall / (precision + recall)


def predict_mock(question: str) -> str:
    q = question.lower()
    if "qlora" in q:
        return "4-bit quantization"
    if "lora" in q:
        return "Low-Rank Adaptation"
    if "mlflow" in q:
        return "experiment tracking and model registry"
    if "vllm" in q:
        return "high-throughput LLM inference server"
    if "dvc" in q:
        return "datasets and large files"
    return "unknown"


def run_eval(dataset_path: Path, mock: bool = True) -> dict[str, Any]:
    records = []
    with dataset_path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))

    em_scores, f1_scores = [], []
    for rec in records:
        pred = predict_mock(rec["question"]) if mock else rec.get("pred", "")
        em_scores.append(exact_match(pred, rec["answer"]))
        f1_scores.append(token_f1(pred, rec["answer"]))

    return {
        "num_samples": len(records),
        "exact_match": sum(em_scores) / max(len(em_scores), 1),
        "f1": sum(f1_scores) / max(len(f1_scores), 1),
        "mock": mock,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=Path("data/eval/domain_qa.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("outputs/latest/eval_results.json"))
    parser.add_argument("--mock", action="store_true", default=True)
    args = parser.parse_args()
    results = run_eval(args.dataset, mock=args.mock)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    out = {"domain_eval": results}
    args.output.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
