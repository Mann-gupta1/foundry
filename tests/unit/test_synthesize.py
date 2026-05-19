"""Tests for synthetic data generation."""

import json
from pathlib import Path

from foundry.data.synthesize import (
    generate_evol_instruct,
    generate_self_instruct,
    load_processed,
    synthesize,
)


def test_self_instruct_mock_variants() -> None:
    pairs = generate_self_instruct("Seed text about LoRA", variants=4, mock=True)
    assert len(pairs) == 4
    for i, p in enumerate(pairs):
        assert p["method"] == "self_instruct"
        assert p["variant"] == i
        assert p["seed_text"] == "Seed text about LoRA"
        assert p["instruction"]
        assert p["response"]


def test_evol_instruct_marks_parent() -> None:
    out = generate_evol_instruct("Explain X", mock=True)
    assert out["method"] == "evol_instruct"
    assert out["parent_instruction"] == "Explain X"
    assert "EVOL" in out["instruction"]


def test_load_processed_empty(tmp_path: Path) -> None:
    assert load_processed(tmp_path) == []


def test_synthesize_end_to_end(tmp_path: Path) -> None:
    processed = tmp_path / "processed"
    processed.mkdir()
    with (processed / "filtered.jsonl").open("w", encoding="utf-8") as f:
        f.write(json.dumps({"id": "r1", "text": "Some seed text"}) + "\n")
        f.write(json.dumps({"id": "r2", "text": "Another seed"}) + "\n")

    out_dir = tmp_path / "synthetic"
    samples = synthesize(processed, out_dir, variants_per_seed=2, mock=True)
    assert (out_dir / "synthetic.jsonl").exists()
    assert len(samples) == 2 * 2 * 2

    methods = {s["method"] for s in samples}
    assert methods == {"self_instruct", "evol_instruct"}
    for s in samples:
        if s["method"] == "self_instruct":
            assert "provenance" in s
            assert s["provenance"]["seed_id"] in {"r1", "r2"}
