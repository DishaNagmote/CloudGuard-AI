"""VM lifecycle: create / get / list / stop / start / delete + negatives."""


def test_create_vm_returns_201_running(cloud):
    result = cloud.create_vm("vm-1")
    assert result["status"] == 201
    assert result["vm"]["state"] == "running"
    assert result["vm"]["ip"].startswith("10.0.1.")


def test_create_vm_empty_name_rejected(cloud):
    assert cloud.create_vm("")["status"] == 400


def test_duplicate_vm_rejected_409(cloud):
    cloud.create_vm("vm-1")
    assert cloud.create_vm("vm-1")["status"] == 409


def test_get_missing_vm_404(cloud):
    assert cloud.get_vm("nope")["status"] == 404


def test_list_vms_filtered_by_state(cloud):
    cloud.create_vm("vm-1")
    cloud.create_vm("vm-2")
    cloud.stop_vm("vm-2")
    assert cloud.list_vms()["count"] == 2
    assert cloud.list_vms(state="running")["count"] == 1
    assert cloud.list_vms(state="stopped")["vms"][0]["name"] == "vm-2"


def test_stop_and_start_vm(cloud):
    cloud.create_vm("vm-1")
    assert cloud.stop_vm("vm-1")["vm"]["state"] == "stopped"
    assert cloud.start_vm("vm-1")["vm"]["state"] == "running"


def test_stop_already_stopped_vm_409(cloud):
    cloud.create_vm("vm-1")
    cloud.stop_vm("vm-1")
    assert cloud.stop_vm("vm-1")["status"] == 409


def test_delete_vm_then_get_404(cloud):
    cloud.create_vm("vm-1")
    assert cloud.delete_vm("vm-1")["status"] == 204
    assert cloud.get_vm("vm-1")["status"] == 404
    assert cloud.delete_vm("vm-1")["status"] == 404
