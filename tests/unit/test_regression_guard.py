"""Tests for regression guard."""

from foundry.eval.regression_guard import check_regression


def test_no_regression() -> None:
    ok, failures = check_regression({"exact_match": 0.9}, {"exact_match": 0.88}, threshold=0.05)
    assert ok
    assert not failures


def test_regression_detected() -> None:
    ok, failures = check_regression({"exact_match": 0.5}, {"exact_match": 0.9}, threshold=0.05)
    assert not ok
    assert failures
