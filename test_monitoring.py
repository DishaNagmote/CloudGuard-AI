"""Monitoring: service health, threshold alerts, uptime, summary."""
import pytest


@pytest.mark.parametrize("svc", ["vm", "vpc", "iam", "kubernetes", "dbaas"])
def test_known_service_healthy(cloud, svc):
    result = cloud.health(svc)
    assert result["healthy"] is True
    assert result["latency_ms"] is not None


def test_unknown_service_unhealthy(cloud):
    assert cloud.health("unknown")["healthy"] is False


def test_metric_below_threshold_no_alert(monitor):
    monitor.record_metric("vm", "cpu_percent", 40)
    assert monitor.evaluate_alerts("vm") == []


def test_warning_and_critical_alerts(monitor):
    monitor.record_metric("vm", "cpu_percent", 80)        # warning (>=75)
    monitor.record_metric("vm", "memory_percent", 97)     # critical (>=95)
    severities = {a["metric"]: a["severity"] for a in monitor.evaluate_alerts("vm")}
    assert severities == {"cpu_percent": "warning", "memory_percent": "critical"}


def test_unknown_metric_rejected(monitor):
    assert monitor.record_metric("vm", "disk_iops", 10)["status"] == 400


def test_uptime_percent(monitor):
    for passed in (True, True, True, False):
        monitor.record_health_check("iam", passed)
    assert monitor.uptime_percent("iam") == 75.0
    assert monitor.uptime_percent("never-checked") is None


def test_health_summary_status_rollup(monitor):
    monitor.record_metric("vm", "cpu_percent", 30)
    monitor.record_metric("dbaas", "latency_ms", 600)     # warning
    monitor.record_metric("iam", "error_rate_percent", 9)  # critical
    summary = monitor.health_summary(["vm", "dbaas", "iam"])
    assert summary["vm"]["status"] == "healthy"
    assert summary["dbaas"]["status"] == "warning"
    assert summary["iam"]["status"] == "critical"
