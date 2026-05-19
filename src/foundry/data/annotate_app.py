"""Streamlit human annotation UI for quality rating."""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

import streamlit as st

DB_PATH = Path(os.environ.get("FOUNDRY_ANNOTATE_DB", "data/annotations.db"))
SYNTHETIC_PATH = Path("data/synthetic/synthetic.jsonl")


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS annotations (
            sample_id TEXT PRIMARY KEY,
            rating INTEGER,
            tags TEXT,
            annotator TEXT,
            created_at TEXT
        )
        """)
    conn.commit()
    conn.close()


def load_samples() -> list[dict]:
    if not SYNTHETIC_PATH.exists():
        return []
    samples = []
    with SYNTHETIC_PATH.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                samples.append(json.loads(line))
    return [s for s in samples if s.get("response")]


def get_annotated_ids() -> set[str]:
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT sample_id FROM annotations").fetchall()
    conn.close()
    return {r[0] for r in rows}


def save_annotation(sample_id: str, rating: int, tags: str, annotator: str) -> None:
    from datetime import datetime, timezone

    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT OR REPLACE INTO annotations VALUES (?, ?, ?, ?, ?)",
        (sample_id, rating, tags, annotator, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()


def main() -> None:
    st.set_page_config(page_title="Foundry Annotator", layout="wide")
    st.title("Foundry — Human Annotation")
    init_db()

    samples = load_samples()
    done = get_annotated_ids()
    queue = [s for s in samples if s.get("id") not in done]

    st.sidebar.metric("Queue", len(queue))
    st.sidebar.metric("Annotated", len(done))

    if not queue:
        st.success("All samples annotated!")
        return

    sample = queue[0]
    st.subheader("Sample")
    st.json({"instruction": sample.get("instruction"), "response": sample.get("response")})

    rating = st.slider("Quality (1-5)", 1, 5, 3)
    tags = st.text_input("Tags (comma-separated)", "general")
    annotator = st.text_input("Annotator ID", "annotator_1")

    if st.button("Submit"):
        save_annotation(sample["id"], rating, tags, annotator)
        st.rerun()


if __name__ == "__main__":
    main()
