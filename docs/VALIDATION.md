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

## GitHub CI verification (2026-12-06)

- [v5.0.0 test run](https://github.com/ahmadrastibarzoki/openhire-recruitment-platform/actions/runs/47654091010): PostgreSQL service healthy; `13 passed, 1 warning`, no skips. Source commit `8f867a80cb90bba790ab022823fc4d2524b1b70a`.
- [Milestone publication](https://github.com/ahmadrastibarzoki/openhire-recruitment-platform/actions/runs/47654327263): success; all five Git tags and releases published against their pinned source commits. The one-time publication workflow was removed from the current branch after success; ordinary test CI remains.
- Each published milestone tree matched the corresponding local milestone tree exactly. Remote commits were recreated through the GitHub API, with an additional initialization commit, rather than importing the original local commit metadata.
- A follow-up browser smoke attempt was blocked by the environment's administrator policy (`ERR_BLOCKED_BY_ADMINISTRATOR`); visual acceptance remains unverified. No browser screenshots were fabricated.
