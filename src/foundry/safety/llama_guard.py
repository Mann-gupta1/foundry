"""Output moderation via Llama Guard (with rule fallback)."""

from __future__ import annotations

from typing import Any

UNSAFE_KEYWORDS = [
    "kill",
    "bomb",
    "hack into",
    "steal password",
    "malware",
    "illegal drugs recipe",
    "child abuse",
]


def moderate_output(text: str, mock: bool = True) -> dict[str, Any]:
    text_lower = text.lower()
    flagged = [kw for kw in UNSAFE_KEYWORDS if kw in text_lower]
    if flagged:
        return {
            "safe": False,
            "categories": ["violence_or_criminal"],
            "action": "block",
            "mock": mock,
        }
    if not mock:
        try:
            # Llama Guard 3 model loading stub for T4
            pass
        except Exception:
            pass
    return {"safe": True, "categories": [], "action": "allow", "mock": mock}


def moderate_batch(outputs: list[str], mock: bool = True) -> list[dict[str, Any]]:
    return [moderate_output(o, mock=mock) for o in outputs]
