# CloudGuard — Interview Q&A (answer honestly, in your own words)

**Q1. Tell me about this project.**
CloudGuard is a Python + Pytest cloud-validation framework with 46 tests.
It covers VM lifecycle, IAM permissions, API security, DBaaS operations and
monitoring alerts — the same areas I validated professionally at Krutrim
Cloud — using in-memory mock APIs, with an HTML report, dashboard and CI.

**Q2. Why mock APIs? Why not real AWS?**
Real cloud needs an account, credentials and cost, and tests would be slow
and flaky. The skill being shown is test design: positive, negative,
boundary and permission cases against a REST status-code contract
(201/400/401/403/404/409/429). The same tests map directly onto real cloud
APIs by swapping the mock client for HTTP calls.

**Q3. Is there AI in CloudGuard AI?**
No ML. Checks are rule-based: regex payload patterns and metric thresholds.
I keep the name from the original idea but I state clearly in the README
that there is no AI/ML inside. I'd rather be accurate than impressive.

**Q4. How do you test IAM / least privilege?**
A parametrized role matrix: viewer can read but not delete, editor can
write, admin can delete. Plus admin-only user deletion (viewer gets 403)
and a duplicate-user test proving re-creation can't silently upgrade a
role to admin — a real privilege-escalation pattern.

**Q5. What API security do you cover?**
Mock-token auth: missing token 401, invalid 403, expired 401; role gating;
rate limiting with 429 after the limit while other clients stay unaffected;
security headers (HSTS, X-Content-Type-Options, X-Frame-Options);
suspicious-payload scanning for SQL injection, DROP TABLE, XSS and path
traversal; required-field validation; password policy.

**Q6. Are the tokens real JWTs?**
No — plain mock strings with an expiry timestamp. The auth *logic* and
status codes are what I test. With a real API I'd use its actual JWT flow
and test signature/expiry against the server.

**Q7. How does monitoring work here?**
Tests feed sample metrics (CPU, memory, latency, error rate). Thresholds
produce warning/critical alerts, health checks roll up into uptime %, and
a summary marks each service healthy/warning/critical. In production the
metrics would come from Prometheus/Grafana; the alert logic is the same.

**Q8. How are tests isolated?**
Pytest fixtures in conftest.py create a fresh mock per test, so no shared
state and no order dependence. Parametrization covers matrices without
copy-paste tests.

**Q9. Reporting and CI?**
pytest-html generates a self-contained HTML report. A dashboard script
reads the real collected test count from pytest, so it can never show a
fake number. GitHub Actions runs the suite on push/PR.

**Q10. Hardest bug scenario / favourite test?**
Viewer deleting an IAM user (403 expected) and expired-token acceptance —
both P0 security cases. I test the negative path first, because in cloud
IAM a wrong "allow" is far worse than a wrong "deny".

**Q11. How is this different from your TestPilot AI project?**
TestPilot tests web/API behaviour from outside — API tests, Playwright UI,
test-case/bug generators. CloudGuard tests cloud-platform behaviour — VM,
IAM, DBaaS, monitoring. Together they show API + UI + cloud validation.

**Q12. What would you add next?**
Real HTTP client against a sandbox cloud API, Allure reporting, contract
tests for response schemas, and VPC/load-balancer cases. Only after each
one actually passes — I don't list planned work as done.

**Do-not-say list:** "AI-powered", "tested on AWS", "JWT authentication",
"production monitoring". Say: mock, rule-based, sample metrics, honest scope.
