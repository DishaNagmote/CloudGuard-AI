# CloudGuard — Test Plan

| | |
|---|---|
| Project | CloudGuard cloud-validation framework |
| Author | Disha Nagmote, Associate SDE-1 (QA) |
| Version | 1.0 — 24 Dec 2026 |
| Stack | Python 3.12, Pytest, pytest-html, GitHub Actions |

## 1. Objective
Validate cloud-service behaviour — VM lifecycle, IAM permissions, API
security, DBaaS operations and monitoring alerts — with fast, repeatable
automated tests, using in-memory mock APIs so no cloud account, credentials
or cost are needed.

## 2. Scope
**In scope**
- VM: create, get, list/filter, stop, start, delete; duplicate/empty/missing negatives
- IAM: viewer/editor/admin permission matrix, role assignment, admin-only delete
- API security: mock-token auth (missing/invalid/expired), role gate,
  rate limiting (429), security headers, suspicious-payload scan,
  required-field validation, password policy
- DBaaS: create, engine validation, connect, numbered backups, delete
- Monitoring: service health (VM/VPC/IAM/Kubernetes/DBaaS), warning/critical
  thresholds, uptime %, health-summary rollup
- Reporting: pytest-html report, generated dashboard, CI on push/PR

**Out of scope (honest)**
- Real cloud APIs (AWS/Krutrim), network/HTTP calls, signed JWTs,
  WAF-grade payload inspection, ML anomaly detection, load/performance
  testing, UI testing (covered separately in TestPilot AI)

## 3. Test strategy
- **Positive + negative + boundary** for every operation: happy path,
  invalid input (400), missing resource (404), conflict (409),
  auth failures (401/403), rate limit (429).
- **Parametrization** for matrices: IAM role × action, 5 service-health
  checks, 4 attack payloads (SQLi, DROP TABLE, XSS, path traversal).
- **Fixtures** (`conftest.py`) give each test a fresh mock — no shared
  state, order-independent, parallel-safe.
- **Status-code contract**: tests assert exact REST status codes, the same
  contract a real cloud API would be tested against.
- **Least-privilege first**: permission tests prove viewer *cannot* delete
  before proving admin *can*.

## 4. Test environment
Local laptop or CI runner; Python ≥3.10; `pip install -r requirements.txt`.
No credentials, no network, full suite <1 second.

## 5. Entry / exit criteria
- Entry: requirements installed, `pytest --collect-only` shows 46 tests.
- Exit: 46/46 passed, HTML report generated, dashboard count matches
  collected count, CI green on GitHub (after upload).

## 6. Risks & mitigations
| Risk | Mitigation |
|---|---|
| Mock drifts from real cloud behaviour | Status codes/state names follow REST + real cloud conventions; README states mock scope |
| Dashboard shows stale/fake count | `generate_dashboard.py` reads real pytest collection, never hand-typed |
| Overclaiming in interviews | INTERVIEW_QA.md gives honest mock-vs-real answers |
| Flattened GitHub upload (happened with TestPilot) | START_HERE upload step: keep `cloudguard/`, `tests/`, `docs/` as folders |

## 7. Deliverables
46 automated tests · `reports/report.html` · `dashboard.html` ·
test cases, bug scenarios, interview Q&A in `docs/` · CI workflow.
