"""Tests for domain evaluation."""

import json
from pathlib import Path

from foundry.eval.eval_domain import (
    exact_match,
    normalize,
    predict_mock,
    run_eval,
    token_f1,
)


def test_normalize_collapses_whitespace() -> None:
    assert normalize("  Hello   World  ") == "hello world"


def test_exact_match_case_insensitive() -> None:
    assert exact_match("Hello", "hello") == 1.0
    assert exact_match("Hi", "Bye") == 0.0


def test_token_f1_basic() -> None:
    assert token_f1("Low Rank Adaptation", "Low Rank Adaptation") == 1.0
    assert token_f1("a b c", "x y z") == 0.0
    f1 = token_f1("low rank", "low rank adaptation")
    assert 0.0 < f1 < 1.0


def test_predict_mock_known_terms() -> None:
    assert "Low-Rank" in predict_mock("What is LoRA?")
    assert "4-bit" in predict_mock("Tell me about QLoRA")
    assert "unknown" == predict_mock("xyz")


def test_run_eval_writes_metrics(tmp_path: Path) -> None:
    ds = tmp_path / "qa.jsonl"
    ds.write_text(
        json.dumps({"question": "What is LoRA?", "answer": "Low-Rank Adaptation"})
        + "\n"
        + json.dumps(
            {"question": "What is vLLM?", "answer": "high-throughput LLM inference server"}
        )
        + "\n",
        encoding="utf-8",
    )
    result = run_eval(ds, mock=True)
    assert result["num_samples"] == 2
    assert 0.0 <= result["exact_match"] <= 1.0
    assert 0.0 <= result["f1"] <= 1.0
    assert result["mock"] is True
