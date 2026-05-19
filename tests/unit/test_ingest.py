"""Tests for data ingestion (mock files)."""

from pathlib import Path

import pytest

from foundry.data.ingest import ingest_directory, ingest_file


@pytest.fixture
def sample_dir(tmp_path: Path) -> Path:
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "a.jsonl").write_text(
        '{"text": "Hello world", "source": "test"}\n',
        encoding="utf-8",
    )
    (samples / "b.txt").write_text("Plain text content.", encoding="utf-8")
    return samples


def test_ingest_jsonl(sample_dir: Path, tmp_path: Path) -> None:
    out = tmp_path / "raw"
    records = ingest_file(sample_dir / "a.jsonl", out)
    assert len(records) == 1
    assert records[0]["text"] == "Hello world"
    assert (out / f"{records[0]['id']}.json").exists()


def test_ingest_directory(sample_dir: Path, tmp_path: Path) -> None:
    out = tmp_path / "raw"
    all_records = ingest_directory(sample_dir, out)
    assert len(all_records) >= 2
