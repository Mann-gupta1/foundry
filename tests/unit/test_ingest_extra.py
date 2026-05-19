"""Extra ingest coverage: csv, txt, unsupported."""

from pathlib import Path

import pytest

from foundry.data.ingest import ingest_csv, ingest_file, ingest_text


def test_ingest_csv(tmp_path: Path) -> None:
    p = tmp_path / "in.csv"
    p.write_text("text,source\nhello,a\nworld,b\n", encoding="utf-8")
    out = tmp_path / "raw"
    records = ingest_csv(p, out)
    assert len(records) == 2
    assert records[0]["text"] == "hello"


def test_ingest_text(tmp_path: Path) -> None:
    p = tmp_path / "in.txt"
    p.write_text("Plain text content here.", encoding="utf-8")
    out = tmp_path / "raw"
    records = ingest_text(p, out)
    assert len(records) == 1
    assert records[0]["text"].startswith("Plain text")


def test_ingest_unsupported_raises(tmp_path: Path) -> None:
    p = tmp_path / "in.xyz"
    p.write_text("data", encoding="utf-8")
    with pytest.raises(ValueError):
        ingest_file(p, tmp_path / "out")
