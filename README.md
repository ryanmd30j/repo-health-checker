# repo-health-checker

[![Tests](https://github.com/ryanmd30j/repo-health-checker/actions/workflows/tests.yml/badge.svg)](https://github.com/ryanmd30j/repo-health-checker/actions/workflows/tests.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A Python CLI tool that scans any public GitHub repository and produces a health report — checking documentation, testing, CI/CD, recent activity, and overall project hygiene.

Built as a DevOps utility: small enough to read in 30 minutes, real enough to drop into a CI/CD pipeline as a quality gate.

---

## Example

```bash
$ python -m repo_health_checker vercel/next.js

Repository Health Report
──────────────────────────────────────────────────
vercel/next.js
The React Framework

  Stars: 128000   Forks: 27500   Open issues: 3200

Overall Score: 92/100 (Excellent)

Checks:
  ✓ README present — Found in repository root
  ✓ Description set — "The React Framework"
  ✓ License declared — License detected
  ✓ Tests detected — Test directory or config found
  ✓ Documentation folder — docs/ found
  ✓ CI/CD pipeline — CI/CD config detected
  ✓ Recent activity — Last commit 0 days ago
  ✓ Multi-language project — 5 language(s): TypeScript, JavaScript, Rust, CSS, MDX

Excellent work — this repo is in great shape.
```

---

## What it checks

| Check | Weight | What it looks for |
|---|---|---|
| README present | 15 | A README file in the repo root |
| Description set | 5 | A meaningful repository description |
| License declared | 10 | A LICENSE file detected by GitHub |
| Tests detected | 20 | Test directories or config files (`tests/`, `__tests__/`, `pytest.ini`, etc.) |
| Documentation folder | 5 | A `docs/` directory |
| CI/CD pipeline | 15 | CI configuration (`.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`, etc.) |
| Recent activity | 15 | A commit in the last 90 days |
| Multi-language project | 5 | More than one language detected |

Scores are weighted out of 100. The grade scale:

- 90+ — Excellent
- 75-89 — Good
- 60-74 — Fair
- 40-59 — Needs work
- < 40 — Poor

---

## Installation

```bash
# Clone the repo
git clone https://github.com/ryanmd30j/repo-health-checker.git
cd repo-health-checker

# Set up a virtual environment
python -m venv venv

# Activate it
# Windows:
.\venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## Usage

```bash
# Scan a repository
python -m repo_health_checker owner/repo-name

# Disable coloured output (useful in CI logs)
python -m repo_health_checker owner/repo-name --no-color

# See help
python -m repo_health_checker --help
```

### Avoiding rate limits

GitHub allows 60 unauthenticated API requests per hour. To bypass that, generate a [personal access token](https://github.com/settings/tokens) and set it as an environment variable:

```bash
# Windows (PowerShell)
$env:GITHUB_TOKEN = "your_token_here"

# macOS / Linux
export GITHUB_TOKEN=your_token_here
```

### Exit codes

The tool returns a meaningful exit code, making it suitable for CI pipelines:

- `0` — Healthy (score ≥ 60)
- `1` — Unhealthy (score < 60)
- `2` — Error (network failure, repo not found, rate limit)

Example use in a script:

```bash
python -m repo_health_checker my-org/my-repo || echo "Health check failed!"
```

---

## Architecture

The project is intentionally split into small, single-purpose modules:This separation matters: `checks.py` is pure logic (no HTTP, no file reads), which makes it trivial to test. `github_client.py` is the only piece that hits the network. `reporter.py` does nothing but format strings.

That separation is why all 39 tests run in under 0.3 seconds.

---

## Tech stack

| Layer | Tools |
|---|---|
| Language | Python 3.11+ |
| HTTP | `requests` |
| Testing | `pytest` |
| CI/CD | GitHub Actions (tests run on Python 3.11, 3.12, 3.13, and 3.14) |
| Style | Type hints throughout, dataclasses, custom exceptions |

---

## Development

Run the test suite locally:

```bash
pytest               # run all tests
pytest -v            # verbose output
pytest --tb=short    # shorter tracebacks on failure
```

Every push to `main` triggers the same test suite via GitHub Actions, run in parallel across 4 Python versions. See the [Actions tab](https://github.com/ryanmd30j/repo-health-checker/actions) for live runs.

---

## Roadmap

Things I might add depending on how the tool gets used:

- [ ] JSON output mode (`--format json`) for piping into other tools
- [ ] GitHub Action that runs this as a status check on PRs
- [ ] Configurable check weights via a `.repo-health.yml` file
- [ ] Additional checks: secrets scanning, dependency freshness, code coverage thresholds

---

## Author

Built by **Ryan D'Souza** — MSc Computer Science (Manchester Metropolitan University), focused on DevOps and security engineering.

- 🌐 [Portfolio](https://portfolio-rust-eta-35.vercel.app)
- 💼 [LinkedIn](https://www.linkedin.com/in/ryan-d-souza-59206a254/)
- 🐙 [GitHub](https://github.com/ryanmd30j)

---

## License

[MIT](LICENSE)