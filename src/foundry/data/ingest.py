"""Ingest raw documents (PDF, JSONL, CSV, text) into data/raw/."""

from __future__ import annotations

import argparse
import csv
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _new_id() -> str:
    return str(uuid.uuid4())


def _metadata(
    source_path: Path, doc_type: str, extra: dict[str, Any] | None = None
) -> dict[str, Any]:
    meta = {
        "id": _new_id(),
        "source": source_path.name,
        "source_path": str(source_path),
        "ingested_at": datetime.now(timezone.utc).isoformat(),
        "document_type": doc_type,
        "language": "unknown",
    }
    if extra:
        meta.update(extra)
    return meta


def ingest_jsonl(path: Path, output_dir: Path) -> list[dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            text = row.get("text") or row.get("content") or ""
            meta = _metadata(
                path, "jsonl", {"text": text, **{k: v for k, v in row.items() if k != "text"}}
            )
            out_path = output_dir / f"{meta['id']}.json"
            out_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            records.append(meta)
    return records


def ingest_csv(path: Path, output_dir: Path) -> list[dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            text = row.get("text") or row.get("content") or ""
            meta = _metadata(path, "csv", {"text": text, **row})
            out_path = output_dir / f"{meta['id']}.json"
            out_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            records.append(meta)
    return records


def ingest_text(path: Path, output_dir: Path) -> list[dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    text = path.read_text(encoding="utf-8")
    meta = _metadata(path, "text", {"text": text})
    out_path = output_dir / f"{meta['id']}.json"
    out_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return [meta]


def ingest_pdf(path: Path, output_dir: Path) -> list[dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        import pdfplumber
    except ImportError:
        meta = _metadata(path, "pdf", {"text": "", "error": "pdfplumber not installed"})
        out_path = output_dir / f"{meta['id']}.json"
        out_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
        return [meta]

    texts: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            t = page.extract_text() or ""
            if t.strip():
                texts.append(t)
    full_text = "\n\n".join(texts)
    meta = _metadata(path, "pdf", {"text": full_text, "page_count": len(texts)})
    out_path = output_dir / f"{meta['id']}.json"
    out_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return [meta]


def ingest_file(path: Path, output_dir: Path) -> list[dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        return ingest_jsonl(path, output_dir)
    if suffix == ".csv":
        return ingest_csv(path, output_dir)
    if suffix == ".txt":
        return ingest_text(path, output_dir)
    if suffix == ".pdf":
        return ingest_pdf(path, output_dir)
    raise ValueError(f"Unsupported file type: {suffix}")


def ingest_directory(input_dir: Path, output_dir: Path) -> list[dict[str, Any]]:
    all_records: list[dict[str, Any]] = []
    for path in sorted(input_dir.iterdir()):
        if path.is_file() and not path.name.startswith("."):
            try:
                all_records.extend(ingest_file(path, output_dir))
            except ValueError:
                continue
    return all_records


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest raw data files")
    parser.add_argument("--input-dir", type=Path, default=Path("data/samples"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/raw"))
    args = parser.parse_args()
    records = ingest_directory(args.input_dir, args.output_dir)
    print(f"Ingested {len(records)} records into {args.output_dir}")


if __name__ == "__main__":
    main()
