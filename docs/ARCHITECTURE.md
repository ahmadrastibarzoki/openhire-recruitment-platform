# Architecture

```mermaid
flowchart LR
    Browser --> FastAPI
    APIClient --> FastAPI
    FastAPI --> Validation
    Validation --> Repository
    Repository --> SQLite
    Repository --> PostgreSQL
    LegacyExcel --> Migration
    Migration --> Repository
```

## Decisions
- One independent project with functional Git tags, not copied infrastructure.
- Use an adapter contract (`add`, `list`, and SQL `set_status`) rather than couple UI to a database. Excel v1 supports single-process usage; SQL v2+ handles persistence via transactions.
- SQLite is the local default, PostgreSQL optional. Data is migrated between stores, not dual-written. SQLAlchemy creates missing tables; production schema migrations are intentionally out of scope.
- FastAPI serves templates and JSON, sharing validated application models. Public roles are fictional static catalog; admin manages applications, not job definitions.
- The admin and integration API are disabled unless secrets are explicitly provided. All test identities and emails are fictitious.

## Limitations
Reference/demo deployment, not enterprise HR software: no resume uploads, malware scanning, multi-tenant RBAC, MFA, production rate limits, privacy workflows, audit trail, idempotency keys, or backup and restore plan. Admin and API queries load records before filtering; suitable for small demos only. Do not collect real applicant data or expose the demo to the public Internet. PostgreSQL requires an actual service and separate integration-test evidence.
