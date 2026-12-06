# Local verification

Each tagged implementation was tested before publication. Test inputs are synthetic.

| Tag | Passed | Skipped |
| --- | ---: | ---: |
| v1.0.0 | 7 | 0 |
| v2.0.0 | 8 | 0 |
| v3.0.0 | 9 | 1 |
| v4.0.0 | 10 | 1 |
| v5.0.0 | 12 | 1 |

Tests exercise form and JSON validation, Excel literal-cell persistence, SQLite writes and status changes, migration, authentication, CSRF, CSV protection and API authorization. PostgreSQL execution was skipped because a dedicated server and driver were not available locally; a service-backed CI test is provided, not claimed as executed. Browser automation could not reach the local preview URL due to environment restrictions; browser rendering and visual acceptance are not verified. These are local development checks, not a penetration test or production certification.
