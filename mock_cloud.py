"""Mock cloud APIs — in-memory only, no real cloud account, no network calls.

Mirrors the VM / IAM / DBaaS validation checks Disha did at Krutrim Cloud,
so the test logic can be practised and shown without cloud credentials.
Status codes follow REST conventions (201 created, 400 bad request,
404 not found, 409 conflict) like a real cloud API would return.
"""

SERVICES = ("vm", "vpc", "iam", "kubernetes", "dbaas")
ROLES = {
    "viewer": ["read"],
    "editor": ["read", "write"],
    "admin": ["read", "write", "delete"],
}
DB_ENGINES = ("postgres", "mysql")


class MockCloud:
    def __init__(self):
        self.vms = {}
        self.users = {}
        self.dbs = {}
        self._ip_counter = 10

    # ---------- VM lifecycle ----------
    def create_vm(self, name, region="blr-1", image="ubuntu-22.04"):
        if not name or not str(name).strip():
            return {"status": 400, "error": "vm name required"}
        if name in self.vms:
            return {"status": 409, "error": "vm exists"}
        self._ip_counter += 1
        self.vms[name] = {
            "name": name, "region": region, "image": image,
            "state": "running", "ip": f"10.0.1.{self._ip_counter}",
        }
        return {"status": 201, "vm": self.vms[name]}

    def get_vm(self, name):
        if name in self.vms:
            return {"status": 200, "vm": self.vms[name]}
        return {"status": 404, "error": "not found"}

    def list_vms(self, state=None):
        vms = list(self.vms.values())
        if state:
            vms = [v for v in vms if v["state"] == state]
        return {"status": 200, "vms": vms, "count": len(vms)}

    def stop_vm(self, name):
        if name not in self.vms:
            return {"status": 404, "error": "not found"}
        if self.vms[name]["state"] == "stopped":
            return {"status": 409, "error": "already stopped"}
        self.vms[name]["state"] = "stopped"
        return {"status": 200, "vm": self.vms[name]}

    def start_vm(self, name):
        if name not in self.vms:
            return {"status": 404, "error": "not found"}
        if self.vms[name]["state"] == "running":
            return {"status": 409, "error": "already running"}
        self.vms[name]["state"] = "running"
        return {"status": 200, "vm": self.vms[name]}

    def delete_vm(self, name):
        if self.vms.pop(name, None):
            return {"status": 204}
        return {"status": 404, "error": "not found"}

    # ---------- IAM ----------
    def create_iam_user(self, name, role="viewer"):
        if role not in ROLES:
            return {"status": 400, "error": "bad role"}
        if name in self.users:
            return {"status": 409, "error": "user exists"}
        self.users[name] = {"name": name, "role": role}
        return {"status": 201, "user": self.users[name]}

    def can(self, name, action):
        role = self.users.get(name, {}).get("role")
        return action in ROLES.get(role, [])

    def assign_role(self, name, role):
        if name not in self.users:
            return {"status": 404, "error": "not found"}
        if role not in ROLES:
            return {"status": 400, "error": "bad role"}
        self.users[name]["role"] = role
        return {"status": 200, "user": self.users[name]}

    def delete_iam_user(self, requester, name):
        """Only an admin can delete another IAM user."""
        if not self.can(requester, "delete"):
            return {"status": 403, "error": "forbidden"}
        if self.users.pop(name, None):
            return {"status": 204}
        return {"status": 404, "error": "not found"}

    # ---------- Database (DBaaS) ----------
    def create_db(self, name, engine="postgres"):
        if engine not in DB_ENGINES:
            return {"status": 400, "error": "unsupported engine"}
        if name in self.dbs:
            return {"status": 409, "error": "db exists"}
        self.dbs[name] = {
            "name": name, "engine": engine, "state": "available",
            "backups": [], "connections": 0,
        }
        return {"status": 201, "db": self.dbs[name]}

    def get_db(self, name):
        if name in self.dbs:
            return {"status": 200, "db": self.dbs[name]}
        return {"status": 404, "error": "not found"}

    def connect_db(self, name):
        if name not in self.dbs:
            return {"status": 404, "error": "not found"}
        if self.dbs[name]["state"] != "available":
            return {"status": 503, "error": "db unavailable"}
        self.dbs[name]["connections"] += 1
        return {"status": 200, "connections": self.dbs[name]["connections"]}

    def backup_db(self, name):
        if name not in self.dbs:
            return {"status": 404, "error": "not found"}
        snapshot = f"{name}-backup-{len(self.dbs[name]['backups']) + 1}"
        self.dbs[name]["backups"].append(snapshot)
        return {"status": 201, "backup": snapshot}

    def delete_db(self, name):
        if self.dbs.pop(name, None):
            return {"status": 204}
        return {"status": 404, "error": "not found"}

    # ---------- Service health ----------
    def health(self, service):
        known = service in SERVICES
        return {
            "service": service,
            "healthy": known,
            "latency_ms": 42 if known else None,
        }
