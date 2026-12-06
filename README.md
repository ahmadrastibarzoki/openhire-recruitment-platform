# OpenHire

A standalone, fictional recruitment platform built as a versioned software engineering demonstration. Use synthetic data only; no real employer or applicant data is included.

## Run locally

Python 3.11+ recommended.

```bash
python -m venv .venv
# activate .venv for your shell
python -m pip install -r requirements.txt
python -m uvicorn openhire.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Submit a fictional application. The local SQLite database is generated under `var/` and ignored by Git. Excel adapter retained for migration.

## Test

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Release

`v4.0.0` — admin workspace. `v3.0.0` — PostgreSQL portability and migration. `v2.0.0` — SQLite/SQLAlchemy database. `v1.0.0` — Excel intake.

This is a local demonstration, not an Internet-hardened HR system. No resume upload or real applicant data is supported. See [CHANGELOG](CHANGELOG.md).

## Storage portability

SQLite is the default. For PostgreSQL, install `requirements-postgres.txt`, create a dedicated local database, and set `OPENHIRE_DATABASE_URL` to its `postgresql+psycopg://...` DSN through your environment. Never commit a real DSN. Use `python -m openhire.migrate --excel path/to/old.xlsx` with the target DSN set; imports preserve IDs and skip existing records. SQL source imports use `--source-url-env NAME`. Run with a dedicated database and no concurrent writers during migration.

## Administration

Set `OPENHIRE_ADMIN_PASSWORD` (at least 12 characters) and `OPENHIRE_SESSION_SECRET` (at least 32 characters) using your shell or a secret manager, then restart the local app and visit `/admin`. Use different random values. Set `OPENHIRE_SECURE_COOKIE=1` behind HTTPS only. Admin is disabled when the secrets are not configured. This single-admin local demo does not implement production RBAC, MFA, rate limiting or audit logging.
