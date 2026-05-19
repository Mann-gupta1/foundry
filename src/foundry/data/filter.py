"""Quality filter: perplexity, dedup, language detection."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from foundry.utils.config_loader import load_config


def load_raw_records(raw_dir: Path) -> list[dict[str, Any]]:
    records = []
    for path in sorted(raw_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        records.append(data)
    return records


def filter_by_perplexity(
    records: list[dict[str, Any]],
    max_perplexity: float = 150.0,
    mock: bool = False,
) -> list[dict[str, Any]]:
    if mock:
        return [r for r in records if len(r.get("text", "")) < 4000]

    try:
        import torch
        from transformers import GPT2LMHeadModel, GPT2TokenizerFast
    except ImportError:
        return filter_by_perplexity(records, max_perplexity, mock=True)

    tokenizer = GPT2TokenizerFast.from_pretrained("gpt2")
    model = GPT2LMHeadModel.from_pretrained("gpt2")
    model.eval()
    kept = []
    for r in records:
        text = r.get("text", "")
        if not text:
            continue
        inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            loss = model(**inputs, labels=inputs["input_ids"]).loss
        ppl = float(torch.exp(loss))
        if ppl <= max_perplexity:
            r["perplexity"] = ppl
            kept.append(r)
    return kept


def deduplicate_records(
    records: list[dict[str, Any]],
    threshold: float = 0.9,
) -> list[dict[str, Any]]:
    unique: list[dict[str, Any]] = []
    try:
        from datasketch import MinHash, MinHashLSH
    except ImportError:
        seen_texts: set[str] = set()
        for r in records:
            t = r.get("text", "").strip().lower()
            if t not in seen_texts:
                seen_texts.add(t)
                unique.append(r)
        return unique

    lsh = MinHashLSH(threshold=threshold, num_perm=128)
    for r in records:
        text = r.get("text", "")
        m = MinHash(num_perm=128)
        for word in text.split():
            m.update(word.encode("utf-8"))
        key = r.get("id", str(len(unique)))
        if not lsh.query(m):
            lsh.insert(key, m)
            unique.append(r)
    return unique


def filter_by_language(
    records: list[dict[str, Any]],
    target_lang: str = "en",
    mock: bool = False,
) -> list[dict[str, Any]]:
    if mock:
        return [r for r in records if r.get("text")]

    try:
        import fasttext
    except ImportError:
        return filter_by_language(records, target_lang, mock=True)

    model = fasttext.load_model("lid.176.bin")
    kept = []
    for r in records:
        text = r.get("text", "")[:1000]
        if not text:
            continue
        labels, _ = model.predict(text.replace("\n", " "))
        lang = labels[0].replace("__label__", "")
        if lang == target_lang:
            r["language"] = lang
            kept.append(r)
    return kept


def run_filter(
    input_dir: Path,
    output_dir: Path,
    config_path: Path | None = None,
    mock: bool = False,
) -> list[dict[str, Any]]:
    cfg = load_config(config_path or Path("config/filter.yaml"))
    records = load_raw_records(input_dir)
    records = filter_by_perplexity(records, cfg.get("max_perplexity", 150), mock=mock)
    records = deduplicate_records(records, cfg.get("dedup_threshold", 0.9))
    records = filter_by_language(records, cfg.get("target_language", "en"), mock=mock)

    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / "filtered.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    return records


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--config", type=Path, default=Path("config/filter.yaml"))
    parser.add_argument("--mock", action="store_true")
    args = parser.parse_args()
    records = run_filter(args.input_dir, args.output_dir, args.config, mock=args.mock)
    print(f"Filtered {len(records)} records -> {args.output_dir}")


if __name__ == "__main__":
    main()
