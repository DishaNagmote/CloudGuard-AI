# CloudGuard — Bug Scenarios These Tests Catch

Realistic cloud defects (the kind found in VM/IAM/DBaaS validation),
which test catches each, and sample bug reports in professional format.
These are scenarios the suite guards against — not bugs found in production.

| # | Scenario | Severity | Caught by |
|---|---|---|---|
| B1 | Duplicate VM create overwrites the running VM instead of 409 | P0 | VM-03 |
| B2 | Viewer role can delete resources (privilege escalation) | P0 | IAM-02, IAM-08 |
| B3 | Re-creating an existing IAM user silently upgrades role to admin | P0 | IAM-06 |
| B4 | Expired token still authenticates | P0 | SEC-04 |
| B5 | Missing token returns 200 / 500 instead of 401 | P0 | SEC-02 |
| B6 | No rate limiting — brute-force / abuse possible | P1 | SEC-06 |
| B7 | SQLi / XSS / path-traversal payload accepted by API | P0 | SEC-08..11 |
| B8 | DB backup overwrites previous snapshot (same name) | P1 | DB-05 |
| B9 | Deleted VM/DB still returned by GET (stale cache) | P0 | VM-08, DB-06 |
| B10 | CPU 97% raises no alert — monitoring blind spot | P0 | MON-08, MON-11 |
| B11 | Uptime shows 100% despite failed health checks | P1 | MON-10 |
| B12 | Stop on stopped VM crashes / corrupts state | P1 | VM-07 |

---

## Sample bug report 1 (P0 — IAM privilege escalation)
**Title:** [IAM] Viewer role is able to delete IAM user — expected 403
**Environment:** CloudGuard mock API v1.0, Python 3.12, pytest
**Steps to reproduce:**
1. Create user `intern` with role `viewer`
2. Create user `victim` with role `viewer`
3. As `intern`, call delete_iam_user("intern", "victim")
**Expected:** 403 Forbidden — only admin can delete users (least privilege)
**Actual:** (bug scenario) 204 — user deleted by viewer
**Impact:** Any read-only user can remove accounts; security/compliance failure
**Evidence:** `tests/test_iam.py::test_only_admin_can_delete_iam_user` fails

## Sample bug report 2 (P0 — expired token accepted)
**Title:** [API Security] Expired bearer token still returns 200
**Steps:** Issue token with ttl=-1 (already expired) → authenticate with it
**Expected:** 401 token expired · **Actual:** (scenario) 200 authenticated
**Impact:** Sessions never expire; stolen tokens usable forever
**Evidence:** `tests/test_api_security.py::test_expired_token_401`

## Sample bug report 3 (P1 — monitoring blind spot)
**Title:** [Monitoring] Memory 97% produces warning only, no critical alert
**Steps:** record_metric("vm", "memory_percent", 97) → evaluate_alerts("vm")
**Expected:** critical alert (threshold 95) · **Actual:** (scenario) warning/none
**Impact:** On-call not paged before OOM/outage
**Evidence:** `tests/test_monitoring.py::test_warning_and_critical_alerts`

## How to use in interviews
Pick B2 or B4. Explain: risk → test design (negative case first) →
status-code contract → how you'd file it (above format) → retest after fix
with the same automated test as regression.
