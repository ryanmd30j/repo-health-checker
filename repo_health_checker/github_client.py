"""GitHub API client for fetching repository data.

This module wraps the GitHub REST API and exposes a clean Python interface
for fetching repository metadata, contents, and recent commits.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import requests


GITHUB_API_BASE = "https://api.github.com"
DEFAULT_TIMEOUT_SECONDS = 10


@dataclass
class RepoData:
    """Container for raw repository data fetched from GitHub."""

    full_name: str
    description: Optional[str]
    stars: int
    forks: int
    open_issues: int
    languages: dict[str, int]
    pushed_at: str
    has_license: bool
    contents: list[str]


class GitHubClientError(Exception):
    """Raised when the GitHub API returns an error or is unreachable."""


def fetch_repo_data(repo_full_name: str, token: Optional[str] = None) -> RepoData:
    """Fetch all the data we need for a repository.

    Args:
        repo_full_name: Repository in 'owner/name' format (e.g. 'ryanmd30j/portfolio').
        token: Optional GitHub personal access token to bypass rate limits.

    Returns:
        RepoData with all the metadata our checks will need.

    Raises:
        GitHubClientError: If the repository can't be reached or doesn't exist.
    """
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    # Main repo metadata
    repo = _get_json(f"{GITHUB_API_BASE}/repos/{repo_full_name}", headers)

    # Languages breakdown
    languages = _get_json(
        f"{GITHUB_API_BASE}/repos/{repo_full_name}/languages", headers
    )

    # Top-level contents (file/folder listing)
    contents_raw = _get_json(
        f"{GITHUB_API_BASE}/repos/{repo_full_name}/contents", headers
    )
    contents = [item["name"] for item in contents_raw]

    return RepoData(
        full_name=repo["full_name"],
        description=repo.get("description"),
        stars=repo.get("stargazers_count", 0),
        forks=repo.get("forks_count", 0),
        open_issues=repo.get("open_issues_count", 0),
        languages=languages,
        pushed_at=repo.get("pushed_at", ""),
        has_license=repo.get("license") is not None,
        contents=contents,
    )


def _get_json(url: str, headers: dict[str, str]) -> dict | list:
    """Make a GET request and return the parsed JSON.

    Raises GitHubClientError with a clear message on any failure.
    """
    try:
        response = requests.get(url, headers=headers, timeout=DEFAULT_TIMEOUT_SECONDS)
    except requests.RequestException as exc:
        raise GitHubClientError(f"Network error contacting GitHub: {exc}") from exc

    if response.status_code == 404:
        raise GitHubClientError(f"Repository or resource not found: {url}")
    if response.status_code == 403:
        raise GitHubClientError(
            "GitHub API rate limit hit. Try setting a GITHUB_TOKEN environment variable."
        )
    if response.status_code >= 400:
        raise GitHubClientError(
            f"GitHub API returned {response.status_code}: {response.text[:200]}"
        )

    return response.json()