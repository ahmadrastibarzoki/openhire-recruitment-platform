# OpenHire — Recruitment Management Platform

[![Tests](https://github.com/ahmadrastibarzoki/openhire-recruitment-platform/actions/workflows/tests.yml/badge.svg)](https://github.com/ahmadrastibarzoki/openhire-recruitment-platform/actions/workflows/tests.yml) · [Versioned releases](https://github.com/ahmadrastibarzoki/openhire-recruitment-platform/releases)

A standalone, versioned software engineering portfolio project: from a simple recruitment form to a database-backed application pipeline and an authenticated REST API. All example roles and records are fictional. **Local demonstration only; use synthetic data.**

## What it demonstrates

- Responsive recruitment landing page, validated application form and UUID reference.
- Storage evolution from Excel to SQLite and optional PostgreSQL through a repository abstraction.
- Idempotent migration of legacy records, retaining IDs and timestamps.
- Admin dashboard: stage counts, search/filter, status updates, CSV export, session auth and CSRF controls.
- REST API with bearer authentication and OpenAPI/Swagger UI.
- Five working development milestones, regression tests and a PostgreSQL CI integration job.

## Releases

| Tag | Main capability | Storage |
|---|---|---|
| `v1.0.0` | Recruitment form | Excel (`.xlsx`) |
| `v2.0.0` | SQL repository | SQLite |
| `v3.0.0` | Database portability and migration | SQLite / PostgreSQL |
| `v4.0.0` | Protected admin dashboard | SQL |
| `v5.0.0` | REST API & integration | SQL |

Use `git switch --detach v1.0.0` (or any tag) to explore the milestones. Return with `git switch main`. These are newly developed milestones, not reconstructed historical employment records.

## Quick start

Python 3.11+ recommended. From the repository:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn openhire.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Submit a fictional application, e.g. Alex Example, `alex@example.test`. The SQLite database is generated in `var/` (not tracked).

## Admin & API configuration

Generate random secrets locally with `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Set the following in your process environment (no real values in Git):

| Variable | Required for | Rule |
|---|---|---|
| `OPENHIRE_ADMIN_PASSWORD` | Admin | >=12 characters |
| `OPENHIRE_SESSION_SECRET` | Admin | >=32 characters |
| `OPENHIRE_API_TOKEN` | Protected API | >=32 characters |
| `OPENHIRE_SECURE_COOKIE` | HTTPS deployment | `1` enables secure cookie |
| `OPENHIRE_DATABASE_URL` | Optional DB | defaults to `sqlite:///var/applications.db` |

Restart the local application after setting secrets. Visit `/admin` for the workspace and `/docs` for interactive API documentation. Admin/API access is disabled when required secrets are absent. Do not reuse the same value across secrets.

## REST endpoints

| Method | Path | Access |
|---|---|---|
| GET | `/api/v1/jobs` | Public fictional roles |
| POST | `/api/v1/applications` | Bearer token |
| GET | `/api/v1/applications?status=new&limit=50&offset=0` | Bearer token |
| PATCH | `/api/v1/applications/{id}/status` | Bearer token |

Example payload in Swagger: `{"name":"Alex Example","email":"alex@example.test","job_id":"data-analyst","note":"Synthetic sample","consent":true}`. Supply your locally generated token using Swagger's Authorize control.

## PostgreSQL and migration

Install `requirements-postgres.txt`, create a dedicated local PostgreSQL database, and supply its DSN via `OPENHIRE_DATABASE_URL` using the `postgresql+psycopg://` driver. Never commit a real DSN. To migrate prior Excel data, set the target URL and run `python -m openhire.migrate --excel path/to/old.xlsx`. To migrate from SQL, supply the name of a source DSN environment variable using `--source-url-env`. IDs are preserved and existing IDs skipped. Run migration in a dedicated database without concurrent writers.

## Testing

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The PostgreSQL integration test skips unless `OPENHIRE_TEST_POSTGRES_URL` is set to a dedicated test database and the driver is installed. CI includes a PostgreSQL service. The published v5.0.0 snapshot passed all 13 tests, including the PostgreSQL integration test, in the [verified CI run](https://github.com/ahmadrastibarzoki/openhire-recruitment-platform/actions/runs/47654091010) on 2026-12-06. See the live badge for subsequent runs. See [architecture and limitations](docs/ARCHITECTURE.md), [changelog](CHANGELOG.md), [local validation](docs/VALIDATION.md) and [security policy](SECURITY.md).

## License

MIT; see [LICENSE](LICENSE).
