"""Command-line entry point for repo-health-checker.

Run with:
    python -m repo_health_checker owner/repo
    python -m repo_health_checker --help
"""

from __future__ import annotations

import argparse
import os
import sys

from .checks import calculate_score, run_all_checks, score_grade
from .github_client import GitHubClientError, fetch_repo_data
from .reporter import format_footer, format_header, format_results


def build_arg_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="repo-health-checker",
        description=(
            "Scan a GitHub repository and produce a health report covering "
            "documentation, testing, CI/CD, activity, and project hygiene."
        ),
        epilog=(
            "Example: python -m repo_health_checker ryanmd30j/portfolio\n"
            "Set the GITHUB_TOKEN environment variable to avoid rate limits."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "repo",
        help="Repository in 'owner/name' format (e.g. ryanmd30j/portfolio)",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable coloured output (useful in CI or when piping to a file)",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Returns an exit code: 0 = healthy, 1 = unhealthy, 2 = error."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN")

    try:
        data = fetch_repo_data(args.repo, token=token)
    except GitHubClientError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    results = run_all_checks(data)
    score = calculate_score(results)
    grade = score_grade(score)

    output = (
        format_header(data, score, grade)
        + format_results(results)
        + format_footer(score)
    )

    if args.no_color:
        output = _strip_ansi(output)

    print(output)

    # Exit code reflects health: 0 if good, 1 if poor (useful for CI integration)
    return 0 if score >= 60 else 1


def _strip_ansi(text: str) -> str:
    """Remove ANSI colour codes from a string."""
    import re

    ansi_escape = re.compile(r"\033\[[0-9;]*m")
    return ansi_escape.sub("", text)


if __name__ == "__main__":
    sys.exit(main())