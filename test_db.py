"""DBaaS: create / connect / backup / delete + negatives."""


def test_create_db_available(cloud):
    result = cloud.create_db("orders")
    assert result["status"] == 201
    assert result["db"]["state"] == "available"
    assert result["db"]["engine"] == "postgres"


def test_create_db_unsupported_engine_400(cloud):
    assert cloud.create_db("orders", engine="oracle")["status"] == 400


def test_duplicate_db_409(cloud):
    cloud.create_db("orders")
    assert cloud.create_db("orders")["status"] == 409


def test_connect_db_counts_connections(cloud):
    cloud.create_db("orders")
    assert cloud.connect_db("orders")["connections"] == 1
    assert cloud.connect_db("orders")["connections"] == 2
    assert cloud.connect_db("ghost")["status"] == 404


def test_backup_db_creates_numbered_snapshots(cloud):
    cloud.create_db("orders")
    assert cloud.backup_db("orders")["backup"] == "orders-backup-1"
    assert cloud.backup_db("orders")["backup"] == "orders-backup-2"
    assert cloud.backup_db("ghost")["status"] == 404


def test_delete_db_then_get_404(cloud):
    cloud.create_db("orders")
    assert cloud.delete_db("orders")["status"] == 204
    assert cloud.get_db("orders")["status"] == 404
