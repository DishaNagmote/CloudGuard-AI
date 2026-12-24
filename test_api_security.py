"""API security: mock-token auth, role gate, rate limit, headers, payload scan."""
import pytest


def _headers(guard, user="disha", role="viewer", ttl=3600):
    token = guard.issue_token(user, role, ttl_seconds=ttl)["token"]
    return {"Authorization": f"Bearer {token}"}


def test_valid_token_authenticates(guard):
    result = guard.authenticate(_headers(guard, role="editor"))
    assert result["status"] == 200
    assert result["user"] == "disha"
    assert result["role"] == "editor"


def test_missing_token_401(guard):
    assert guard.authenticate({})["status"] == 401
    assert guard.authenticate({"Authorization": "Token abc"})["status"] == 401


def test_invalid_token_403(guard):
    assert guard.authenticate({"Authorization": "Bearer fake"})["status"] == 403


def test_expired_token_401(guard):
    headers = _headers(guard, ttl=-1)  # already expired
    assert guard.authenticate(headers)["status"] == 401


def test_require_role_blocks_viewer_from_admin_action(guard):
    assert guard.require_role(_headers(guard, role="viewer"), "admin")["status"] == 403
    assert guard.require_role(_headers(guard, role="admin"), "admin")["status"] == 200


def test_rate_limit_returns_429_after_limit(guard):
    for _ in range(5):
        assert guard.check_rate_limit("client-1")["status"] == 200
    assert guard.check_rate_limit("client-1")["status"] == 429
    # A different client is unaffected.
    assert guard.check_rate_limit("client-2")["status"] == 200


def test_security_headers_missing_reported(guard):
    ok = guard.check_security_headers({
        "Strict-Transport-Security": "max-age=31536000",
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
    })
    assert ok == {"status": 200, "missing": []}
    bad = guard.check_security_headers({"X-Frame-Options": "DENY"})
    assert bad["status"] == 400
    assert "strict-transport-security" in bad["missing"]


@pytest.mark.parametrize("payload", [
    "name=' OR 1=1 --",
    "1; DROP TABLE users",
    "<script>alert(1)</script>",
    "../../etc/passwd",
])
def test_suspicious_payload_flagged(guard, payload):
    assert guard.scan_payload(payload)["status"] == 400


def test_clean_payload_and_required_fields(guard):
    assert guard.scan_payload({"name": "vm-1", "region": "blr-1"})["status"] == 200
    assert guard.validate_payload({"name": "vm-1"}, ["name", "region"])["missing"] == ["region"]
    assert guard.validate_payload({"name": "vm-1", "region": "blr-1"},
                                  ["name", "region"])["status"] == 200


def test_password_policy(guard):
    assert guard.check_password_policy("weak")["status"] == 400
    assert guard.check_password_policy("Str0ng!pass")["status"] == 200
