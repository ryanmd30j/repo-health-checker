"""Output formatter for health check results.

This module handles the visual side: ANSI colours, layout, emoji glyphs.
It contains no logic — just formatting. That keeps it easy to swap out
later (e.g. for JSON output, HTML output, plain text for CI logs).
"""

from __future__ import annotations

from .checks import CheckResult
from .github_client import RepoData


# ANSI escape codes for colours (work in modern terminals)
class Colour:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"

    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    CYAN = "\033[36m"
    GREY = "\033[90m"


# Symbols (Unicode — should render in any modern terminal)
PASS_GLYPH = "✓"
FAIL_GLYPH = "✗"


def format_header(repo: RepoData, score: int, grade: str) -> str:
    """Format the report header with repo name and overall score."""
    score_colour = _colour_for_score(score)

    return (
        f"\n{Colour.BOLD}{Colour.CYAN}Repository Health Report{Colour.RESET}\n"
        f"{Colour.DIM}{'─' * 50}{Colour.RESET}\n"
        f"{Colour.BOLD}{repo.full_name}{Colour.RESET}\n"
        f"{Colour.DIM}{repo.description or 'No description'}{Colour.RESET}\n\n"
        f"  Stars: {repo.stars}   Forks: {repo.forks}   Open issues: {repo.open_issues}\n\n"
        f"{Colour.BOLD}Overall Score:{Colour.RESET} "
        f"{score_colour}{Colour.BOLD}{score}/100{Colour.RESET} "
        f"{score_colour}({grade}){Colour.RESET}\n"
    )


def format_results(results: list[CheckResult]) -> str:
    """Format a list of check results into a clean report body."""
    lines = [f"\n{Colour.BOLD}Checks:{Colour.RESET}"]

    for result in results:
        glyph = (
            f"{Colour.GREEN}{PASS_GLYPH}{Colour.RESET}"
            if result.passed
            else f"{Colour.RED}{FAIL_GLYPH}{Colour.RESET}"
        )
        name_colour = Colour.RESET if result.passed else Colour.YELLOW
        lines.append(
            f"  {glyph} {name_colour}{result.name}{Colour.RESET} "
            f"{Colour.DIM}— {result.detail}{Colour.RESET}"
        )

    return "\n".join(lines) + "\n"


def format_footer(score: int) -> str:
    """Format a short footer with a recommendation."""
    if score >= 90:
        message = "Excellent work — this repo is in great shape."
    elif score >= 75:
        message = "Good repository hygiene. Small wins available."
    elif score >= 60:
        message = "Fair shape. A few quick improvements would boost this significantly."
    elif score >= 40:
        message = "Needs work. Focus on the failed checks above."
    else:
        message = "This repo could use some love. Start with a README and a license."

    return f"\n{Colour.DIM}{message}{Colour.RESET}\n"


def _colour_for_score(score: int) -> str:
    """Return the ANSI colour code appropriate for a given score."""
    if score >= 75:
        return Colour.GREEN
    if score >= 50:
        return Colour.YELLOW
    return Colour.RED