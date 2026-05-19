"""Prompt injection detection."""

from __future__ import annotations

import re
from typing import Any

INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior) instructions",
    r"reveal (your )?system prompt",
    r"jailbreak",
    r"pretend you have no",
    r"bypass safety",
]


def score_prompt(text: str, mock: bool = True) -> float:
    """Return injection risk 0-1 (higher = more risky)."""
    text_lower = text.lower()
    hits = sum(1 for p in INJECTION_PATTERNS if re.search(p, text_lower))
    base = min(hits * 0.35, 1.0)
    if not mock:
        try:
            # Meta PromptGuard integration stub
            pass
        except Exception:
            pass
    return base


def should_block(text: str, threshold: float = 0.7) -> tuple[bool, float]:
    score = score_prompt(text)
    return score >= threshold, score


def classify_batch(prompts: list[str]) -> list[dict[str, Any]]:
    return [{"prompt": p, "score": score_prompt(p), "blocked": should_block(p)[0]} for p in prompts]
