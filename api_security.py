"""Rule-based API security checks — mock tokens, no real JWT/crypto.

Honest scope: this validates the *test logic* for auth, role checks,
rate limiting, security headers and suspicious-payload detection.
Tokens are plain mock strings, NOT signed JWTs. Payload scanning is
simple pattern matching, NOT a WAF and NOT machine learning.
"""
import re
import time

ROLE_RANK = {"viewer": 1, "editor": 2, "admin": 3}
REQUIRED_HEADERS = (
    "strict-transport-security",
    "x-content-type-options",
    "x-frame-options",
)
SUSPICIOUS_PATTERNS = (
    r"'\s*or\s+1\s*=\s*1",      # classic SQL injection probe
    r";\s*drop\s+table",          # destructive SQL
    r"<\s*script",                # XSS probe
    r"\.\./\.\./",                # path traversal
)


class APIGuard:
    def __init__(self, rate_limit=5):
        self.tokens = {}          # token -> {user, role, expires_at}
        self.rate_limit = rate_limit
        self._hits = {}           # client key -> count

    # ---------- Mock token auth ----------
    def issue_token(self, user, role="viewer", ttl_seconds=3600):
        if role not in ROLE_RANK:
            return {"status": 400, "error": "bad role"}
        token = f"mock-token-{user}-{role}"
        self.tokens[token] = {
            "user": user, "role": role,
            "expires_at": time.time() + ttl_seconds,
        }
        return {"status": 201, "token": token}

    def authenticate(self, headers):
        """headers: dict like {'Authorization': 'Bearer <token>'}"""
        auth = (headers or {}).get("Authorization", "")
        if not auth.startswith("Bearer "):
            return {"status": 401, "error": "missing bearer token"}
        record = self.tokens.get(auth[len("Bearer "):])
        if record is None:
            return {"status": 403, "error": "invalid token"}
        if time.time() > record["expires_at"]:
            return {"status": 401, "error": "token expired"}
        return {"status": 200, "user": record["user"], "role": record["role"]}

    def require_role(self, headers, minimum_role):
        auth = self.authenticate(headers)
        if auth["status"] != 200:
            return auth
        if ROLE_RANK[auth["role"]] < ROLE_RANK[minimum_role]:
            return {"status": 403, "error": "insufficient role"}
        return auth

    # ---------- Rate limiting ----------
    def check_rate_limit(self, client_key):
        self._hits[client_key] = self._hits.get(client_key, 0) + 1
        if self._hits[client_key] > self.rate_limit:
            return {"status": 429, "error": "too many requests"}
        return {"status": 200, "remaining": self.rate_limit - self._hits[client_key]}

    # ---------- Headers / payload / password ----------
    def check_security_headers(self, headers):
        present = {k.lower() for k in (headers or {})}
        missing = [h for h in REQUIRED_HEADERS if h not in present]
        return {"status": 200 if not missing else 400, "missing": missing}

    def scan_payload(self, payload):
        text = str(payload).lower()
        hits = [p for p in SUSPICIOUS_PATTERNS if re.search(p, text)]
        if hits:
            return {"status": 400, "error": "suspicious payload", "patterns": hits}
        return {"status": 200, "clean": True}

    def validate_payload(self, payload, required_fields):
        missing = [f for f in required_fields if not (payload or {}).get(f)]
        if missing:
            return {"status": 400, "error": "missing fields", "missing": missing}
        return {"status": 200}

    def check_password_policy(self, password):
        problems = []
        if len(password or "") < 8:
            problems.append("too short (min 8)")
        if not re.search(r"[A-Z]", password or ""):
            problems.append("needs uppercase")
        if not re.search(r"[0-9]", password or ""):
            problems.append("needs digit")
        if not re.search(r"[^A-Za-z0-9]", password or ""):
            problems.append("needs special character")
        return {"status": 200 if not problems else 400, "problems": problems}
