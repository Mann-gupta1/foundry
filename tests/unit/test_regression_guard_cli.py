"""CLI-level tests for regression_guard."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data), encoding="utf-8")


def test_regression_cli_pass(tmp_path: Path) -> None:
    cur = tmp_path / "cur.json"
    base = tmp_path / "base.json"
    _write_json(cur, {"domain_eval": {"exact_match": 0.9}})
    _write_json(base, {"domain_eval": {"exact_match": 0.88}})
    res = subprocess.run(
        [
            sys.executable,
            "-m",
            "foundry.eval.regression_guard",
            "--current",
            str(cur),
            "--baseline",
            str(base),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0
    assert "PASSED" in res.stdout


def test_regression_cli_fail(tmp_path: Path) -> None:
    cur = tmp_path / "cur.json"
    base = tmp_path / "base.json"
    _write_json(cur, {"domain_eval": {"exact_match": 0.5}})
    _write_json(base, {"domain_eval": {"exact_match": 0.95}})
    res = subprocess.run(
        [
            sys.executable,
            "-m",
            "foundry.eval.regression_guard",
            "--current",
            str(cur),
            "--baseline",
            str(base),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 1
    assert "FAILED" in res.stdout
