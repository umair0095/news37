# End-to-end tests (Selenium + pytest)

## Setup
```bash
pip install -r requirements-dev.txt     # needs Chrome installed
```
The tests run against the live site by default
(https://news37-ec24656.apps.d1.comp-teach.qmul.ac.uk). Set `E2E_BASE_URL` to test
another server. The seeded account defaults to `testuser1` / `News37-Test-Pass!`
(override with `E2E_USERNAME` / `E2E_PASSWORD`).

## Quick start (copy-paste)
```bash
git clone <REPO-URL> && cd <REPO-FOLDER>
git checkout main && git pull
python -m venv .venv
source .venv/bin/activate            # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
E2E_DEMO=1 pytest e2e                # PowerShell: $env:E2E_DEMO="1"; pytest e2e
```
Needs Google Chrome installed. The live site must have the test users
(`python manage.py seed_users`, password in `e2e/config.py`) and some articles.
Type check: `mypy e2e --ignore-missing-imports`.

## Run (one command)
```bash
pytest e2e                                       # live site (default)
E2E_BASE_URL=http://localhost:8000 pytest e2e    # local dev server
E2E_DEMO=1 pytest e2e                            # visible browser, ~0.5 s between actions
```
Demo delay: `E2E_DEMO_DELAY=0.5`. Headless is on unless demo mode (`E2E_HEADLESS=0` to force).

## Element hooks
Elements are found by `data-testid` **or** `id` (`support.tid`), e.g. `#profile-save`,
`#form-error`, `#favourite-<articleId>`, `#favourites-list`, `#favourite-undo`.
Cards are found by `.n37-card[data-article-id]`.

## Unit tests vs e2e
Run unit tests with explicit labels so Django does not import `e2e/`:
`python manage.py test accounts news api`
