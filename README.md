# News37

News37 is a single-page news portal that brings together headlines from UK news RSS feeds (BBC News, The Guardian, Sky News and The Independent). Readers can browse and search articles by category, save favourites and discuss stories in comment threads.

Built with **Django 6.1** (JSON web API) and **Vue 3 + Vue Router + Pinia** (frontend), for ECS639U group coursework, group 37.

**Live site:** https://news37-ec24656.apps.d1.comp-teach.qmul.ac.uk

---

## Test accounts

All five accounts use the same password: **`News37-Test-Pass!`**

| Username | Email | Date of birth |
|---|---|---|
| `testuser1` | testuser1@example.com | 14 Mar 1995 |
| `testuser2` | testuser2@example.com | 02 Jul 1998 |
| `testuser3` | testuser3@example.com | 23 Nov 2001 |
| `testuser4` | testuser4@example.com | 30 Jan 1989 |
| `testuser5` | testuser5@example.com | 09 Jun 2004 |

These accounts are fictitious. They are created (or reset) with `python manage.py seed_users`.

---

## Features

**Required functionality**
- Sign up, log in and log out with Django's authentication framework and a custom user model (email and date of birth).
- Profile page to edit username, email and date of birth.
- Browse articles by category, search them, and page through results.
- Add and remove favourites, managed from the profile page.
- Comment on articles and reply to other users' comments.
- News refreshed automatically from 30 RSS feeds every 6 hours by a cron job.

**Beyond the minimum**
- Live search as you type, with a clear button; search, category and page are kept in the URL so results can be shared and survive the Back button.
- Heart button on every article card and on the article page, with an Undo bar after removing a favourite on the profile page.
- Owners can delete their own comments; a deleted comment with replies shows "This comment was deleted" and keeps its replies.
- Accessibility: skip link, focus management on navigation, `aria-pressed` toggles, screen-reader labels, reduced-motion support and WCAG AA colour contrast.
- API entry point at `/api/`, links between resources, JSON 404s, and production security settings that pass `manage.py check --deploy`.

---

## Project structure

| Folder | Contents |
|---|---|
| `accounts/` | Custom `User` model, signup, login, logout and profile API, `seed_users` command |
| `news/` | `Category`, `Article`, `Favourite` and `Comment` models, articles, favourites and comments API, `fetch_news` and `seed_test_articles` commands |
| `api/` | Serves the built Vue app for every non-API URL, plus the `/api/` entry point |
| `project/` | Django settings, URLs and the scheduled job (`CRONJOBS`) |
| `frontend/` | Vue 3 + TypeScript app (Vite), Pinia stores, Vue Router routes |
| `e2e/` | Selenium + pytest end-to-end tests |

---

## Requirements

- Python 3.13 (3.12 also works locally)
- Node.js 22 and npm
- Google Chrome (only for the e2e tests)

---

## Setup

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cd frontend && npm install && cd ..
```

On Windows PowerShell, activate the virtual environment with `.venv\Scripts\Activate.ps1`.

Create the database, the test accounts and the news articles:

```bash
export DJANGO_DEBUG=true
python manage.py migrate
python manage.py seed_users
python manage.py fetch_news
python manage.py seed_test_articles
```

- `seed_users` creates the five test accounts above.
- `fetch_news` downloads the latest articles from all 30 RSS feeds.
- `seed_test_articles` adds nine fixed "Larkspur" articles dated 30 days ago, so tests never depend on a particular live news story.

Optional, for the Django admin at `/admin/`:

```bash
python manage.py createsuperuser
```

---

## Running the backend and frontend

Run two terminals from the repository root, both with the virtual environment active.

**Terminal 1 – Django API on port 8000**

```bash
DJANGO_DEBUG=true python manage.py runserver
```

**Terminal 2 – Vue dev server on port 5173**

```bash
cd frontend
npm run dev
```

Open **http://localhost:5173**. Vite serves the Vue app and forwards every `/api/...` request to Django on port 8000. (Opening http://localhost:8000 directly only works after a production build, see below.)

**Production build**

```bash
cd frontend && npm run build && cd ..
DJANGO_DEBUG=true python manage.py runserver
```

`npm run build` type-checks the frontend with `vue-tsc`, then writes the app into `api/static/api/spa/` and `api/templates/api/spa/index.html`, which Django serves at http://localhost:8000. The deployment runs the same build through `build.sh`.

---

## Environment variables

None are needed locally except `DJANGO_DEBUG=true`. In production they are set on the Unified Platform, never in Git.

**Django**

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_SECRET_KEY` | insecure development key | Secret key. **Must be set in production.** |
| `DJANGO_DEBUG` | `false` | `true` for local development and unit tests |
| `DJANGO_ALLOWED_HOSTS` | `*` | Comma-separated host names |
| `CSRF_TRUSTED_ORIGINS` | `http://localhost:8000,http://127.0.0.1:8000` | Comma-separated trusted origins |
| `USE_PROXY_HEADERS` | `false` | Trust `X-Forwarded-*` headers behind the platform proxy |
| `SESSION_COOKIE_SECURE` | `true` when `DJANGO_DEBUG` is off | Send the session cookie over HTTPS only |
| `CSRF_COOKIE_SECURE` | `true` when `DJANGO_DEBUG` is off | Send the CSRF cookie over HTTPS only |
| `CSRF_COOKIE_SAMESITE` | `Lax` | SameSite policy for the CSRF cookie |
| `CSRF_USE_SESSIONS` | `false` | Store the CSRF token in the session instead of a cookie |
| `SECURE_HSTS_SECONDS` | `3600` when `DJANGO_DEBUG` is off, else `0` | HTTP Strict Transport Security max-age |
| `SECURE_SSL_REDIRECT` | `false` | Redirect HTTP to HTTPS in Django (the platform already serves HTTPS only) |

**Database** (SQLite `db.sqlite3` is used when these are not set; the platform sets them for PostgreSQL)

| Variable | Purpose |
|---|---|
| `DATABASE_SERVICE_NAME` | Name of the database service |
| `DATABASE_ENGINE` | `postgresql`, `mysql` or `sqlite` |
| `DATABASE_NAME`, `DATABASE_USER`, `DATABASE_PASSWORD` | Connection details |
| `<SERVICE_NAME>_SERVICE_HOST`, `<SERVICE_NAME>_SERVICE_PORT` | Host and port, provided by the platform |

**End-to-end tests**

| Variable | Default | Purpose |
|---|---|---|
| `E2E_BASE_URL` | the live site | Site to test, e.g. `http://localhost:5173` |
| `E2E_DEMO` | `0` | `1` shows the browser and pauses between actions |
| `E2E_DEMO_DELAY` | `0.5` | Seconds to pause after each action in demo mode |
| `E2E_HEADLESS` | `1` (`0` in demo mode) | Hide or show the browser |
| `E2E_TIMEOUT` | `10` | Seconds each explicit wait allows |
| `E2E_USERNAME`, `E2E_PASSWORD` | `testuser1`, `News37-Test-Pass!` | Account the tests log in with |

---

## Unit tests

```bash
DJANGO_DEBUG=true python manage.py test accounts news api
```

The app labels are needed so that Django does not try to import the Selenium tests in `e2e/`. The suite covers the accounts, articles, categories, favourites, comments and API routing views, including validation, authentication, permissions, CSRF and HTTP methods.

---

## End-to-end tests

The Selenium tests run against the **live site by default** and need Google Chrome. Selenium downloads the matching ChromeDriver automatically.

**Run all e2e tests (one command)**

```bash
python -m pytest e2e
```

**Demo mode** (visible browser, about 0.5 seconds between user actions)

```bash
E2E_DEMO=1 python -m pytest e2e
```

**Against the local dev servers** (both servers from "Running the backend and frontend" must be running)

```bash
E2E_BASE_URL=http://localhost:5173 python -m pytest e2e
```

On Windows PowerShell, set variables first, e.g. `$env:E2E_DEMO="1"; python -m pytest e2e`.

**What the tests do**
- They use the seeded `testuser1` account and create fresh `e2e_xxxxxxxx` accounts for the sign-up test.
- They never depend on a particular news story: they open whichever article is first, or use the fixed "Larkspur" test articles.
- Every wait is an explicit wait; the only pause is the optional demo-mode delay.
- Comments created during a run are deleted again at the end of each test.

If an old Homebrew `chromedriver` is installed and macOS blocks it, remove it with `brew uninstall --cask chromedriver` so Selenium can download the correct version.

---

## Static type checking

```bash
mypy accounts news api project e2e --ignore-missing-imports --exclude migrations
```

The frontend is type-checked with `vue-tsc` as part of `npm run build`.

---

## API overview

All endpoints return JSON. Requests that change data need a logged-in session and the `X-CSRFToken` header (the CSRF cookie is set by `GET /api/auth/csrf/`).

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/` | Entry point with links to every resource |
| GET | `/api/auth/csrf/` | Sets the CSRF cookie |
| POST | `/api/auth/signup/` | Create an account and log in |
| POST | `/api/auth/login/` | Log in |
| POST | `/api/auth/logout/` | Log out |
| GET | `/api/auth/me/` | Current user, or `null` |
| GET, PATCH | `/api/auth/profile/` | View or edit the profile (login required) |
| GET | `/api/articles/?q=&category=&page=` | Search, filter and page through articles (9 per page) |
| GET | `/api/articles/<id>/` | One article |
| GET | `/api/categories/` | All categories |
| GET | `/api/favourites/` | Your favourites (login required) |
| PUT, DELETE | `/api/favourites/<article id>/` | Save or remove a favourite (login required) |
| GET, POST | `/api/articles/<id>/comments/` | Comment threads, or post a comment or reply (posting requires login) |
| GET, DELETE | `/api/comments/<id>/` | One comment, or delete your own comment |

---

## Scheduled news refresh

`project/settings.py` registers a `django-crontab` job that runs `fetch_news` every 6 hours. The Unified Platform clears the crontab on every redeploy, so after each deployment run this in the pod terminal:

```bash
python manage.py crontab add
crontab -l
```

`fetch_news` can also be run by hand at any time; it skips any feed that fails and never creates duplicate articles.

---

## Deployment

The app is deployed on the QMUL Unified Platform from the `main` branch.

1. Merge changes into `main` through a pull request.
2. Press **Update** on the platform. `build.sh` installs the npm packages and builds the Vue app, Python packages come from `requirements.txt`, and migrations are applied.
3. In the pod terminal, re-register the cron job with `python manage.py crontab add` and check it with `crontab -l`.
4. If the database is new, run `python manage.py seed_users`, `python manage.py fetch_news` and `python manage.py seed_test_articles`.
