"""Evaluate LLM outputs offline, with no API key needed.

Scoring functions for relevance (keyword overlap), length/format checks and
a simple rubric scorer, plus a mock provider interface so the whole thing
runs offline. Built November 2026 as a portfolio project.
"""
import re
from dataclasses import dataclass, field


def _words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def keyword_overlap_score(expected_keywords, output):
    """Fraction of expected keywords present in the output (0.0-1.0).

    Returns 0.0 for an empty keyword list and 1.0 when every keyword appears.
    """
    if not expected_keywords:
        return 0.0
    found = _words(output)
    hits = sum(1 for kw in expected_keywords if kw.lower() in found)
    return hits / len(expected_keywords)


def length_check(output, min_words=10, max_words=500):
    """Check the output length. Returns (passed, word_count, message)."""
    count = len(output.split())
    if count < min_words:
        return False, count, f"too short: {count} words (minimum {min_words})"
    if count > max_words:
        return False, count, f"too long: {count} words (maximum {max_words})"
    return True, count, f"ok: {count} words"


def format_check(output, must_start_with=None, must_contain=None, no_banned=None):
    """Check simple format rules. Returns (passed, [failures])."""
    failures = []
    if must_start_with and not output.lstrip().startswith(must_start_with):
        failures.append(f"does not start with {must_start_with!r}")
    for item in must_contain or []:
        if item not in output:
            failures.append(f"missing required text {item!r}")
    for item in no_banned or []:
        if item in output:
            failures.append(f"contains banned text {item!r}")
    return not failures, failures


def rubric_score(output, criteria):
    """Score an output against a rubric.

    criteria: list of {"name": str, "weight": float, "check": callable}.
    Each check returns a score 0.0-1.0. Returns (weighted score 0.0-1.0, per-criterion dict).
    """
    total_weight = sum(c.get("weight", 1.0) for c in criteria)
    if total_weight == 0 or not criteria:
        return 0.0, {}
    per_criterion, weighted = {}, 0.0
    for c in criteria:
        score = max(0.0, min(1.0, float(c["check"](output))))
        per_criterion[c["name"]] = score
        weighted += score * c.get("weight", 1.0)
    return weighted / total_weight, per_criterion


@dataclass
class Evaluation:
    prompt: str
    output: str
    keyword_score: float
    length_ok: bool
    format_ok: bool
    rubric: float
    overall: float
    notes: list = field(default_factory=list)


class MockProvider:
    """A fake LLM provider: maps prompts to canned outputs, so evaluation
    runs fully offline. Register responses with add()."""

    def __init__(self):
        self._responses = {}

    def add(self, prompt, response):
        self._responses[prompt] = response

    def generate(self, prompt):
        return self._responses.get(prompt, "I don't know how to answer that.")


def evaluate(prompt, output, expected_keywords=None, criteria=None,
              min_words=10, max_words=500):
    """Run all checks on one (prompt, output) pair and return an Evaluation."""
    kw = keyword_overlap_score(expected_keywords or [], output)
    length_ok, count, _ = length_check(output, min_words, max_words)
    format_ok, failures = format_check(output)
    rubric, per = rubric_score(output, criteria or [])
    parts = [kw, 1.0 if length_ok else 0.0, 1.0 if format_ok else 0.0]
    if criteria:
        parts.append(rubric)
    overall = sum(parts) / len(parts)
    notes = []
    if not length_ok:
        notes.append(f"length: {count} words")
    notes.extend(failures)
    return Evaluation(prompt, output, kw, length_ok, format_ok, rubric, overall, notes)
