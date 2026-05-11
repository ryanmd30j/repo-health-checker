"""Unit tests for the checks module.

Each test follows the Arrange-Act-Assert pattern. We build minimal
RepoData fixtures, run a single check, and assert the result.
"""

from __future__ import annotations

from repo_health_checker.checks import (
    calculate_score,
    check_ci_cd,
    check_description,
    check_documentation,
    check_license,
    check_multiple_languages,
    check_readme,
    check_recent_activity,
    check_tests,
    score_grade,
)
from repo_health_checker.github_client import RepoData


# ---------- Helpers ----------


def make_repo(**overrides) -> RepoData:
    """Build a RepoData with sensible defaults, overridable per test."""
    defaults = {
        "full_name": "test/repo",
        "description": "A test repository",
        "stars": 0,
        "forks": 0,
        "open_issues": 0,
        "languages": {"Python": 100},
        "pushed_at": "2026-05-10T12:00:00Z",
        "has_license": False,
        "contents": [],
    }
    defaults.update(overrides)
    return RepoData(**defaults)


# ---------- README check ----------


def test_check_readme_passes_when_readme_present() -> None:
    repo = make_repo(contents=["README.md", "src", "package.json"])
    result = check_readme(repo)
    assert result.passed is True
    assert "README present" in result.name


def test_check_readme_passes_case_insensitive() -> None:
    repo = make_repo(contents=["readme.md"])
    assert check_readme(repo).passed is True


def test_check_readme_fails_when_missing() -> None:
    repo = make_repo(contents=["src", "package.json"])
    result = check_readme(repo)
    assert result.passed is False
    assert "No README" in result.detail


# ---------- Description check ----------


def test_check_description_passes_when_set() -> None:
    repo = make_repo(description="A meaningful project description")
    assert check_description(repo).passed is True


def test_check_description_fails_when_empty() -> None:
    repo = make_repo(description="")
    assert check_description(repo).passed is False


def test_check_description_fails_when_none() -> None:
    repo = make_repo(description=None)
    assert check_description(repo).passed is False


# ---------- License check ----------


def test_check_license_passes_when_present() -> None:
    repo = make_repo(has_license=True)
    assert check_license(repo).passed is True


def test_check_license_fails_when_missing() -> None:
    repo = make_repo(has_license=False)
    assert check_license(repo).passed is False


# ---------- Tests check ----------


def test_check_tests_passes_with_tests_folder() -> None:
    repo = make_repo(contents=["src", "tests", "README.md"])
    assert check_tests(repo).passed is True


def test_check_tests_passes_with_pytest_ini() -> None:
    repo = make_repo(contents=["pytest.ini", "src"])
    assert check_tests(repo).passed is True


def test_check_tests_fails_when_no_indicators() -> None:
    repo = make_repo(contents=["src", "README.md"])
    assert check_tests(repo).passed is False


# ---------- Documentation check ----------


def test_check_documentation_passes_with_docs_folder() -> None:
    repo = make_repo(contents=["src", "docs"])
    assert check_documentation(repo).passed is True


def test_check_documentation_fails_without_docs_folder() -> None:
    repo = make_repo(contents=["src", "README.md"])
    assert check_documentation(repo).passed is False


# ---------- CI/CD check ----------


def test_check_ci_cd_passes_with_github_workflows() -> None:
    repo = make_repo(contents=[".github", "src"])
    assert check_ci_cd(repo).passed is True


def test_check_ci_cd_passes_with_circleci() -> None:
    repo = make_repo(contents=[".circleci", "src"])
    assert check_ci_cd(repo).passed is True


def test_check_ci_cd_fails_without_ci_config() -> None:
    repo = make_repo(contents=["src", "README.md"])
    assert check_ci_cd(repo).passed is False


# ---------- Recent activity check ----------


def test_check_recent_activity_fails_when_no_pushed_at() -> None:
    repo = make_repo(pushed_at="")
    assert check_recent_activity(repo).passed is False


def test_check_recent_activity_fails_when_stale() -> None:
    # A push from 2020 is definitely older than 90 days
    repo = make_repo(pushed_at="2020-01-01T00:00:00Z")
    assert check_recent_activity(repo).passed is False


# ---------- Multiple languages check ----------


def test_check_multiple_languages_passes_with_multiple() -> None:
    repo = make_repo(languages={"Python": 100, "JavaScript": 50})
    assert check_multiple_languages(repo).passed is True


def test_check_multiple_languages_fails_with_single() -> None:
    repo = make_repo(languages={"Python": 100})
    assert check_multiple_languages(repo).passed is False


def test_check_multiple_languages_fails_with_none() -> None:
    repo = make_repo(languages={})
    assert check_multiple_languages(repo).passed is False


# ---------- Scoring ----------


def test_calculate_score_all_passing() -> None:
    repo = make_repo(
        contents=["README.md", "tests", "docs", ".github"],
        has_license=True,
        languages={"Python": 100, "JavaScript": 50},
        pushed_at="2026-05-10T12:00:00Z",
    )
    from repo_health_checker.checks import run_all_checks

    results = run_all_checks(repo)
    score = calculate_score(results)
    # Score depends on activity calculation, but should be high
    assert score >= 90


def test_calculate_score_all_failing() -> None:
    repo = make_repo(
        contents=[],
        description=None,
        has_license=False,
        languages={},
        pushed_at="",
    )
    from repo_health_checker.checks import run_all_checks

    results = run_all_checks(repo)
    score = calculate_score(results)
    assert score == 0


def test_calculate_score_handles_empty_list() -> None:
    assert calculate_score([]) == 0


# ---------- Grading ----------


def test_score_grade_excellent() -> None:
    assert score_grade(95) == "Excellent"
    assert score_grade(90) == "Excellent"


def test_score_grade_good() -> None:
    assert score_grade(80) == "Good"
    assert score_grade(75) == "Good"


def test_score_grade_fair() -> None:
    assert score_grade(65) == "Fair"
    assert score_grade(60) == "Fair"


def test_score_grade_needs_work() -> None:
    assert score_grade(50) == "Needs work"
    assert score_grade(40) == "Needs work"


def test_score_grade_poor() -> None:
    assert score_grade(30) == "Poor"
    assert score_grade(0) == "Poor"