"""Unit tests for the reporter module.

We're testing formatting, so most assertions check that key strings
appear in the output. We don't try to assert on exact whitespace.
"""

from __future__ import annotations

import re

from repo_health_checker.checks import CheckResult
from repo_health_checker.github_client import RepoData
from repo_health_checker.reporter import (
    format_footer,
    format_header,
    format_results,
)


# ---------- Helpers ----------


def make_repo(**overrides) -> RepoData:
    defaults = {
        "full_name": "test/repo",
        "description": "Description",
        "stars": 10,
        "forks": 2,
        "open_issues": 1,
        "languages": {"Python": 100},
        "pushed_at": "2026-05-10T12:00:00Z",
        "has_license": True,
        "contents": ["README.md"],
    }
    defaults.update(overrides)
    return RepoData(**defaults)


def strip_ansi(text: str) -> str:
    """Remove ANSI escape codes for cleaner assertions."""
    return re.sub(r"\033\[[0-9;]*m", "", text)


# ---------- Header ----------


def test_format_header_includes_repo_name() -> None:
    repo = make_repo(full_name="ryanmd30j/portfolio")
    output = strip_ansi(format_header(repo, score=75, grade="Good"))
    assert "ryanmd30j/portfolio" in output


def test_format_header_includes_score_and_grade() -> None:
    repo = make_repo()
    output = strip_ansi(format_header(repo, score=85, grade="Good"))
    assert "85/100" in output
    assert "Good" in output


def test_format_header_includes_stats() -> None:
    repo = make_repo(stars=42, forks=7, open_issues=3)
    output = strip_ansi(format_header(repo, score=80, grade="Good"))
    assert "42" in output
    assert "7" in output
    assert "3" in output


def test_format_header_handles_missing_description() -> None:
    repo = make_repo(description=None)
    output = strip_ansi(format_header(repo, score=50, grade="Needs work"))
    assert "No description" in output


# ---------- Results ----------


def test_format_results_includes_all_check_names() -> None:
    results = [
        CheckResult(name="README present", passed=True, detail="found"),
        CheckResult(name="Tests detected", passed=False, detail="missing"),
    ]
    output = strip_ansi(format_results(results))
    assert "README present" in output
    assert "Tests detected" in output


def test_format_results_shows_pass_glyph_for_passing_checks() -> None:
    results = [CheckResult(name="Test", passed=True, detail="ok")]
    output = strip_ansi(format_results(results))
    assert "✓" in output


def test_format_results_shows_fail_glyph_for_failing_checks() -> None:
    results = [CheckResult(name="Test", passed=False, detail="bad")]
    output = strip_ansi(format_results(results))
    assert "✗" in output


def test_format_results_includes_details() -> None:
    results = [
        CheckResult(name="Test", passed=True, detail="some specific detail here"),
    ]
    output = strip_ansi(format_results(results))
    assert "some specific detail here" in output


# ---------- Footer ----------


def test_format_footer_excellent_for_high_scores() -> None:
    output = strip_ansi(format_footer(95))
    assert "Excellent" in output


def test_format_footer_recommends_action_for_low_scores() -> None:
    output = strip_ansi(format_footer(30))
    # Low score footer should encourage starting basics
    assert "README" in output or "license" in output.lower()