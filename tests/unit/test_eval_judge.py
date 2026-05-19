"""Tests for LLM judge."""

from foundry.eval.eval_judge import CRITERIA, mock_score, run_judge


def test_mock_score_returns_all_criteria() -> None:
    s = mock_score("instr", "a response")
    assert set(s.keys()) == set(CRITERIA)
    for v in s.values():
        assert isinstance(v, float)


def test_run_judge_averages() -> None:
    samples = [
        {"instruction": "i1", "response": "short"},
        {"instruction": "i2", "response": "x" * 200},
    ]
    out = run_judge(samples, use_mock=True)
    assert out["mock"] is True
    assert len(out["per_sample"]) == 2
    assert set(out["averages"].keys()) == set(CRITERIA)
