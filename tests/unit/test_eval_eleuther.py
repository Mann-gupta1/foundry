"""Tests for lm-eval wrapper (mock)."""

from foundry.eval.eval_eleuther import run_lm_eval


def test_run_lm_eval_mock_returns_all_tasks() -> None:
    out = run_lm_eval(["mmlu", "gsm8k"], limit=5, mock=True)
    assert set(out.keys()) == {"mmlu", "gsm8k"}
    for v in out.values():
        assert v["mock"] is True
        assert v["limit"] == 5
        assert "acc" in v
