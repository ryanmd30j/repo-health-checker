"""Health checks for repository data.

Each check is a small, pure function: it takes a RepoData and returns
a CheckResult. No I/O, no network — pure logic. That makes them trivial
to unit test.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from .github_client import RepoData


@dataclass
class CheckResult:
    """The outcome of a single health check."""

    name: str
    passed: bool
    detail: str
    weight: int = 10  # contribution to overall score (out of 100)


# README detection: look for files starting with 'readme' (case-insensitive)
README_PATTERNS = ("readme.md", "readme.rst", "readme.txt", "readme")

# Test detection: any of these names suggests tests are present
TEST_INDICATORS = (
    "tests",
    "test",
    "__tests__",
    "spec",
    "specs",
    "pytest.ini",
    "jest.config.js",
    "jest.config.ts",
)

# Documentation indicators
DOCS_INDICATORS = ("docs", "doc", "documentation")

# CI/CD config files
CI_INDICATORS = (".github", ".gitlab-ci.yml", ".circleci", "Jenkinsfile", "azure-pipelines.yml")


def check_readme(repo: RepoData) -> CheckResult:
    """Check whether the repository has a README file."""
    lower_contents = {name.lower() for name in repo.contents}
    has_readme = any(pattern in lower_contents for pattern in README_PATTERNS)

    return CheckResult(
        name="README present",
        passed=has_readme,
        detail="Found in repository root" if has_readme else "No README file found",
        weight=15,
    )


def check_description(repo: RepoData) -> CheckResult:
    """Check whether the repository has a description."""
    has_description = bool(repo.description and repo.description.strip())

    return CheckResult(
        name="Description set",
        passed=has_description,
        detail=(
            f'"{repo.description}"' if has_description else "No description on the repo page"
        ),
        weight=5,
    )


def check_license(repo: RepoData) -> CheckResult:
    """Check whether the repository has a LICENSE file."""
    return CheckResult(
        name="License declared",
        passed=repo.has_license,
        detail="License detected" if repo.has_license else "No license — consider adding one",
        weight=10,
    )


def check_tests(repo: RepoData) -> CheckResult:
    """Check whether the repository looks like it contains tests."""
    lower_contents = {name.lower() for name in repo.contents}
    has_tests = any(indicator in lower_contents for indicator in TEST_INDICATORS)

    return CheckResult(
        name="Tests detected",
        passed=has_tests,
        detail="Test directory or config found" if has_tests else "No tests detected",
        weight=20,
    )


def check_documentation(repo: RepoData) -> CheckResult:
    """Check whether the repository has a docs folder."""
    lower_contents = {name.lower() for name in repo.contents}
    has_docs = any(indicator in lower_contents for indicator in DOCS_INDICATORS)

    return CheckResult(
        name="Documentation folder",
        passed=has_docs,
        detail="docs/ found" if has_docs else "No dedicated documentation folder",
        weight=5,
    )


def check_ci_cd(repo: RepoData) -> CheckResult:
    """Check whether the repository has CI/CD configuration."""
    lower_contents = {name.lower() for name in repo.contents}
    has_ci = any(indicator.lower() in lower_contents for indicator in CI_INDICATORS)

    return CheckResult(
        name="CI/CD pipeline",
        passed=has_ci,
        detail="CI/CD config detected" if has_ci else "No CI/CD configuration found",
        weight=15,
    )


def check_recent_activity(repo: RepoData) -> CheckResult:
    """Check whether the repository has been updated in the last 90 days."""
    if not repo.pushed_at:
        return CheckResult(
            name="Recent activity",
            passed=False,
            detail="No recent push data available",
            weight=15,
        )

    last_push = datetime.fromisoformat(repo.pushed_at.replace("Z", "+00:00"))
    days_since = (datetime.now(timezone.utc) - last_push).days
    is_active = days_since <= 90

    return CheckResult(
        name="Recent activity",
        passed=is_active,
        detail=(
            f"Last commit {days_since} days ago"
            if is_active
            else f"Stale: last commit {days_since} days ago"
        ),
        weight=15,
    )


def check_multiple_languages(repo: RepoData) -> CheckResult:
    """Check whether the project uses more than one programming language."""
    language_count = len(repo.languages)

    return CheckResult(
        name="Multi-language project",
        passed=language_count >= 2,
        detail=f"{language_count} language(s): {', '.join(repo.languages.keys()) or 'none detected'}",
        weight=5,
    )


def run_all_checks(repo: RepoData) -> list[CheckResult]:
    """Run every health check and return the results."""
    return [
        check_readme(repo),
        check_description(repo),
        check_license(repo),
        check_tests(repo),
        check_documentation(repo),
        check_ci_cd(repo),
        check_recent_activity(repo),
        check_multiple_languages(repo),
    ]


def calculate_score(results: list[CheckResult]) -> int:
    """Calculate an overall health score out of 100."""
    total_weight = sum(r.weight for r in results)
    if total_weight == 0:
        return 0

    earned_weight = sum(r.weight for r in results if r.passed)
    return round((earned_weight / total_weight) * 100)


def score_grade(score: int) -> str:
    """Return a human-readable grade for a given score."""
    if score >= 90:
        return "Excellent"
    if score >= 75:
        return "Good"
    if score >= 60:
        return "Fair"
    if score >= 40:
        return "Needs work"
    return "Poor"