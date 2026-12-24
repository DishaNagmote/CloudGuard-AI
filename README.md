# CloudGuard — Cloud Validation Test Framework

By **Disha Nagmote** · Associate SDE-1 (QA) · Python + Pytest

Automated validation for cloud services — **VM lifecycle, IAM permissions,
API security, DBaaS and monitoring alerts** — mirroring the cloud validation
work I do professionally (VM, VPC, Load Balancer, IAM, Kubernetes, DBaaS).

**46 tests passing** · HTML report · dashboard · GitHub Actions CI

## Honest scope (read this first)

- ✅ Implemented: in-memory **mock cloud APIs** with REST-style status codes
  (201/400/401/403/404/409/429), IAM least-privilege checks, mock-token auth,
  rate limiting, security-header and suspicious-payload checks, DB
  create/connect/backup, metric thresholds with warning/critical alerts,
  uptime calculation, pytest-html report, generated dashboard, CI workflow.
- ❌ Not claimed: no real AWS/Krutrim account, no network calls, tokens are
  plain mock strings (not signed JWTs), payload scanning is regex patterns
  (not a WAF), alerts are thresholds (not ML anomaly detection).
- Why mock? The test logic — positive, negative, boundary and permission
  cases — is the skill being demonstrated, and it runs anywhere in <1 second
  without cloud credentials or cost.

## Run it

```bash
pip install -r requirements.txt
pytest -v
pytest --html=reports/report.html --self-contained-html   # HTML report
python3 generate_dashboard.py                              # refresh dashboard.html
```

Expected: `46 passed`. Open `reports/report.html` and `dashboard.html` in a browser.

## Structure

```
CloudGuard-AI/
├── cloudguard/
│   ├── mock_cloud.py     # VM lifecycle, IAM users/roles, DBaaS, service health
│   ├── api_security.py   # mock-token auth, role gate, rate limit, headers, payload scan
│   └── monitoring.py     # metric thresholds, alerts, uptime, health summary
├── tests/
│   ├── conftest.py       # shared fixtures (cloud / guard / monitor)
│   ├── test_vm.py            # 8 tests
│   ├── test_iam.py           # 8 tests (incl. parametrized role matrix)
│   ├── test_api_security.py  # 13 tests (incl. 4 injection/XSS/traversal payloads)
│   ├── test_db.py            # 6 tests
│   └── test_monitoring.py    # 11 tests (incl. 5 service-health cases)
├── docs/
│   ├── TEST_PLAN.md · TEST_CASES.md · BUG_SCENARIOS.md · INTERVIEW_QA.md
├── dashboard.html            # generated — real collected test count
├── generate_dashboard.py
├── .github/workflows/ci.yml
└── requirements.txt
```

## Docs

- [Test plan](docs/TEST_PLAN.md) — scope, strategy, entry/exit criteria, risks
- [Test cases](docs/TEST_CASES.md) — every case: ID, steps, expected, automated test
- [Bug scenarios](docs/BUG_SCENARIOS.md) — realistic defects these tests catch, sample bug reports
- [Interview Q&A](docs/INTERVIEW_QA.md) — explain this project honestly in interviews

## Resume line (only after you run it yourself)

> CloudGuard — Python/Pytest cloud-validation framework (46 tests): mock VM
> lifecycle, IAM least-privilege, API auth/rate-limit/security checks, DBaaS
> backup/connect and monitoring threshold alerts; pytest-html reporting,
> dashboard and GitHub Actions CI.
