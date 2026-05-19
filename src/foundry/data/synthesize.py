"""Synthetic data generation: self-instruct and evol-instruct."""

from __future__ import annotations

import argparse
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SELF_INSTRUCT_TEMPLATE = (
    "Given the following seed text, create an instruction-response pair for fine-tuning.\n"
    "Seed: {seed}\n"
    "Respond in JSON with keys: instruction, response"
)

EVOL_MUTATIONS = [
    "Make the instruction more complex and multi-step.",
    "Add constraints requiring reasoning before answering.",
    "Rephrase to require domain-specific vocabulary.",
]


def _mock_pair(seed: str, variant: int) -> dict[str, str]:
    return {
        "instruction": f"Explain the following concept (variant {variant}): {seed[:80]}",
        "response": f"This text discusses: {seed[:200]}",
    }


def generate_self_instruct(
    seed: str,
    variants: int = 3,
    mock: bool = False,
) -> list[dict[str, Any]]:
    pairs = []
    for i in range(variants):
        if mock:
            pair = _mock_pair(seed, i)
        else:
            try:
                from transformers import pipeline

                gen = pipeline("text2text-generation", model="google/flan-t5-small", max_length=128)
                out = gen(SELF_INSTRUCT_TEMPLATE.format(seed=seed[:500]))[0]["generated_text"]
                pair = json.loads(out) if out.strip().startswith("{") else _mock_pair(seed, i)
            except Exception:
                pair = _mock_pair(seed, i)
        pairs.append(
            {
                "id": str(uuid.uuid4()),
                "instruction": pair["instruction"],
                "response": pair["response"],
                "seed_text": seed,
                "method": "self_instruct",
                "variant": i,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }
        )
    return pairs


def generate_evol_instruct(
    instruction: str,
    mock: bool = False,
) -> dict[str, Any]:
    if mock:
        mutated = f"[EVOL] {instruction}"
    else:
        mutated = f"{EVOL_MUTATIONS[0]} Original: {instruction}"
    return {
        "id": str(uuid.uuid4()),
        "instruction": mutated,
        "response": "",
        "parent_instruction": instruction,
        "method": "evol_instruct",
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def load_processed(input_dir: Path) -> list[dict[str, Any]]:
    path = input_dir / "filtered.jsonl"
    if not path.exists():
        return []
    records = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


def synthesize(
    input_dir: Path,
    output_dir: Path,
    variants_per_seed: int = 3,
    mock: bool = False,
) -> list[dict[str, Any]]:
    seeds = load_processed(input_dir)
    all_samples: list[dict[str, Any]] = []
    for seed_rec in seeds:
        text = seed_rec.get("text", "")
        if not text:
            continue
        pairs = generate_self_instruct(text, variants=variants_per_seed, mock=mock)
        for p in pairs:
            evol = generate_evol_instruct(p["instruction"], mock=mock)
            p["provenance"] = {
                "seed_id": seed_rec.get("id"),
                "seed_text_hash": hash(text) % 10**8,
                "params": {"variants": variants_per_seed, "mock": mock},
            }
            all_samples.append(p)
            all_samples.append(evol)

    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / "synthetic.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for s in all_samples:
            f.write(json.dumps(s) + "\n")
    return all_samples


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/synthetic"))
    parser.add_argument("--variants", type=int, default=3)
    parser.add_argument("--mock", action="store_true")
    args = parser.parse_args()
    samples = synthesize(args.input_dir, args.output_dir, args.variants, mock=args.mock)
    print(f"Generated {len(samples)} synthetic samples")


if __name__ == "__main__":
    main()
