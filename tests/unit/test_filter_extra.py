"""Extra filter coverage: load_raw_records + run_filter end-to-end."""

import json
from pathlib import Path

from foundry.data.filter import load_raw_records, run_filter


def test_load_raw_records(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "a.json").write_text(json.dumps({"id": "1", "text": "hi"}), encoding="utf-8")
    (raw / "b.json").write_text(json.dumps({"id": "2", "text": "bye"}), encoding="utf-8")
    records = load_raw_records(raw)
    assert len(records) == 2


def test_run_filter_end_to_end(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "a.json").write_text(json.dumps({"id": "1", "text": "Some English text"}))
    (raw / "b.json").write_text(json.dumps({"id": "2", "text": "Some English text"}))
    (raw / "c.json").write_text(json.dumps({"id": "3", "text": "Unique content here"}))

    cfg = tmp_path / "filter.yaml"
    cfg.write_text(
        "max_perplexity: 999\ndedup_threshold: 0.5\ntarget_language: en\n", encoding="utf-8"
    )

    out = tmp_path / "processed"
    records = run_filter(raw, out, cfg, mock=True)
    assert (out / "filtered.jsonl").exists()
    assert len(records) >= 1
