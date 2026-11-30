"""Tests for prompt_evaluator (runs offline, no API key)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from prompt_evaluator import (
    MockProvider, evaluate, format_check, keyword_overlap_score,
    length_check, rubric_score,
)


def test_keyword_overlap_full_and_partial():
    assert keyword_overlap_score(["a", "b", "c"], "a b c") == 1.0
    assert keyword_overlap_score(["a", "b", "c", "d"], "a b") == 0.5


def test_keyword_overlap_empty_keywords():
    assert keyword_overlap_score([], "anything") == 0.0


def test_length_check_bounds():
    ok, count, _ = length_check("one two three", min_words=2, max_words=5)
    assert ok and count == 3
    ok, _, _ = length_check("one", min_words=2)
    assert not ok
    ok, _, _ = length_check(" ".join(["word"] * 10), max_words=5)
    assert not ok


def test_format_check_pass_and_fail():
    ok, failures = format_check("Hello world", must_start_with="Hello",
                                must_contain=["world"], no_banned=["bad"])
    assert ok and failures == []
    ok, failures = format_check("Hello world", must_contain=["missing"])
    assert not ok and failures


def test_rubric_score_weighted():
    criteria = [
        {"name": "has_number", "weight": 3.0,
         "check": lambda t: 1.0 if "42" in t else 0.0},
        {"name": "short", "weight": 1.0,
         "check": lambda t: 1.0 if len(t) < 20 else 0.0},
    ]
    score, per = rubric_score("The answer is 42", criteria)
    assert per == {"has_number": 1.0, "short": 1.0}
    assert score == 1.0
    assert rubric_score("anything", []) == (0.0, {})


def test_mock_provider_default_response():
    provider = MockProvider()
    provider.add("hi", "hello there")
    assert provider.generate("hi") == "hello there"
    assert "don't know" in provider.generate("unknown prompt")


def test_evaluate_end_to_end():
    result = evaluate("Name a fruit", "An apple a day keeps the doctor away.",
                      expected_keywords=["apple"], min_words=3)
    assert result.keyword_score == 1.0
    assert result.length_ok
    assert result.overall > 0.5
