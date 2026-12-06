# Changelog

## v5.0.0 — REST integration
- Public job catalog and bearer-protected application create/list/status endpoints.
- OpenAPI/Swagger documentation, bounded pagination parameters and shared validation.
- API authorization, invalid input and status transitions tested.
- No production readiness claim; local demo only.

## v4.0.0 — Management workspace
- Password-gated admin, signed session, CSRF protection and disabled-by-default configuration.
- Search, stage filters, status updates, CSV export and pipeline counts.
- Authentication/authorization, CSRF and CSV formula-injection regression tests.

## v3.0.0 — Database portability
- PostgreSQL adapter via SQLAlchemy and optional psycopg driver.
- Idempotent import of Excel or SQL applications by ID.
- Dedicated PostgreSQL integration test and CI service. PostgreSQL execution requires a configured test DB.

## v2.0.0 — SQLite
- SQLAlchemy repository interface; persistent SQLite database default.
- Excel adapter retained for migration; SQLite integration test.

## v1.0.0 — Excel intake
- Fictional job cards, form validation, explicit consent and generated UUID references.
- Atomic local workbook persistence with literal text cells.
- Automated API/form and workbook tests.
