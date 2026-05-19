"""Tests for quality filter (mocked perplexity)."""

from foundry.data.filter import (
    deduplicate_records,
    filter_by_language,
    filter_by_perplexity,
)


def test_deduplicate() -> None:
    records = [
        {"text": "same text here", "id": "1"},
        {"text": "same text here", "id": "2"},
        {"text": "different content", "id": "3"},
    ]
    result = deduplicate_records(records, threshold=0.9)
    assert len(result) == 2


def test_filter_perplexity_mock() -> None:
    records = [{"text": "short", "id": "1"}, {"text": "x" * 5000, "id": "2"}]
    result = filter_by_perplexity(records, max_perplexity=150.0, mock=True)
    assert len(result) >= 1


def test_filter_language_mock() -> None:
    records = [{"text": "Hello this is English text.", "id": "1"}]
    result = filter_by_language(records, target_lang="en", mock=True)
    assert len(result) == 1
