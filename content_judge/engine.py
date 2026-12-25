"""Small, dependency-free decision engine for content drafts."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

DEFAULT_RUBRIC = {
    "threshold": 18,
    "dimensions": {
        "clarity": "The point is understandable without extra context.",
        "audience_fit": "The draft names or clearly serves one audience problem.",
        "evidence": "Claims are supported, qualified, or explicitly framed as opinion.",
        "actionability": "The reader has a practical next step.",
        "specificity": "The draft avoids generic advice and empty superlatives.",
    },
}

_BANNED = (
    "guaranteed", "guarantee", "revolutionary", "best ever", "number one",
    "game-changing", "game changer", "risk-free", "instant results",
)
_NUMBER = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?\s*(?:%|percent|days?|weeks?|months?|years?|x)?(?![\w])", re.I)
_QUALIFIER = re.compile(r"\b(may|can|often|typically|in our view|for example|hypothesis|estimate)\b", re.I)
_CTA = re.compile(r"\b(try|check|compare|ask|measure|reply|save|write|start|review|download)\b", re.I)


def _score(text: str, dimension: str) -> int:
    words = text.split()
    sentences = re.split(r"[.!?]+", text)
    if dimension == "clarity":
        return 5 if 20 <= len(words) <= 180 and len(sentences) >= 2 else 3
    if dimension == "audience_fit":
        return 5 if re.search(r"\b(you|your|teams?|founders?|editors?|readers?|customers?)\b", text, re.I) else 2
    if dimension == "evidence":
        return 5 if _QUALIFIER.search(text) or "source:" in text.lower() else 3
    if dimension == "actionability":
        return 5 if _CTA.search(text) else 2
    if dimension == "specificity":
        generic = sum(text.lower().count(term) for term in ("unlock", "elevate", "leverage", "world-class", "content is king"))
        return 5 if generic == 0 and len(set(words)) >= min(35, len(words)) * 0.55 else 3
    raise ValueError(f"unknown dimension: {dimension}")


def claim_gate(text: str, allowed_numbers: set[str] | None = None) -> dict[str, Any]:
    """Return clean/blocked plus explainable violations; never calls a model."""
    allowed_numbers = {str(n).lower().replace(" ", "") for n in (allowed_numbers or set())}
    violations: list[dict[str, str]] = []
    lower = text.lower()
    for phrase in _BANNED:
        if re.search(rf"\b{re.escape(phrase)}\b", lower):
            violations.append({"rule": "banned_claim", "match": phrase, "why": "Absolute or inflated language needs human proof."})
    for match in _NUMBER.finditer(text):
        raw = match.group(0).strip().lower().replace(" ", "")
        is_year = raw.isdigit() and 2000 <= int(raw) <= 2100
        if raw not in allowed_numbers and not is_year:
            violations.append({"rule": "untraceable_number", "match": match.group(0), "why": "Numbers must be supplied in the allowed evidence set."})
    return {"status": "blocked" if violations else "clean", "violations": violations}


def judge(text: str, rubric: dict[str, Any] | None = None, allowed_numbers: set[str] | None = None) -> dict[str, Any]:
    rubric = rubric or DEFAULT_RUBRIC
    gate = claim_gate(text, allowed_numbers)
    scores = {name: _score(text, name) for name in rubric["dimensions"]}
    total = sum(scores.values())
    threshold = int(rubric.get("threshold", 18))
    passed = gate["status"] == "clean" and total >= threshold and min(scores.values()) >= 3
    return {"verdict": "pass" if passed else "revise", "score": total, "threshold": threshold,
            "scores": scores, "claim_gate": gate, "next_step": "Publish only after human approval." if passed else "Revise the lowest-scoring dimension and clear every claim violation."}


def load_rubric(path: str | Path | None) -> dict[str, Any]:
    if path is None:
        return DEFAULT_RUBRIC
    import json
    return json.loads(Path(path).read_text(encoding="utf-8"))
