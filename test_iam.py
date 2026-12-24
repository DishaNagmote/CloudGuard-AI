"""IAM: roles, least-privilege permissions, admin-only delete."""
import pytest


@pytest.mark.parametrize("role,action,allowed", [
    ("viewer", "read", True),
    ("viewer", "delete", False),
    ("editor", "write", True),
    ("admin", "delete", True),
])
def test_role_permissions(cloud, role, action, allowed):
    cloud.create_iam_user("disha", role)
    assert cloud.can("disha", action) is allowed


def test_iam_bad_role_rejected(cloud):
    assert cloud.create_iam_user("x", "superuser")["status"] == 400


def test_duplicate_iam_user_409(cloud):
    cloud.create_iam_user("disha", "viewer")
    assert cloud.create_iam_user("disha", "admin")["status"] == 409


def test_assign_role_upgrades_permissions(cloud):
    cloud.create_iam_user("disha", "viewer")
    assert not cloud.can("disha", "write")
    assert cloud.assign_role("disha", "editor")["status"] == 200
    assert cloud.can("disha", "write")
    assert cloud.assign_role("ghost", "editor")["status"] == 404


def test_only_admin_can_delete_iam_user(cloud):
    cloud.create_iam_user("boss", "admin")
    cloud.create_iam_user("intern", "viewer")
    cloud.create_iam_user("victim", "viewer")
    assert cloud.delete_iam_user("intern", "victim")["status"] == 403
    assert cloud.delete_iam_user("boss", "victim")["status"] == 204
