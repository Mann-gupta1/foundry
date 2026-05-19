"""Tests for the PEFT benchmark CLI."""

import json
import subprocess
import sys
from pathlib import Path


def test_benchmark_writes_three_methods(tmp_path: Path) -> None:
    out = tmp_path / "peft.json"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "foundry.training.benchmark_peft",
            "--max-steps",
            "5",
            "--output",
            str(out),
        ],
        check=True,
        cwd=Path(__file__).resolve().parents[2],
    )
    data = json.loads(out.read_text(encoding="utf-8"))
    methods = {r["method"] for r in data}
    assert methods == {"lora", "qlora", "dora"}
    for r in data:
        assert r["mock"] is True
        assert r["training_time_sec"] >= 0
