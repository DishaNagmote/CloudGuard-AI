"""Monitoring checks — mock metrics, threshold alerts, uptime math.

Honest scope: metrics are numbers passed in by tests (or sample data),
not scraped from Prometheus/Grafana/a real cloud. Alerting is plain
threshold comparison, not anomaly-detection ML.
"""

# metric -> (warning threshold, critical threshold); higher is worse
THRESHOLDS = {
    "cpu_percent": (75, 90),
    "memory_percent": (80, 95),
    "latency_ms": (500, 1000),
    "error_rate_percent": (2, 5),
}


class Monitor:
    def __init__(self):
        self.metrics = {}   # service -> {metric: latest value}
        self.checks = {}    # service -> [True/False, ...]

    def record_metric(self, service, metric, value):
        if metric not in THRESHOLDS:
            return {"status": 400, "error": "unknown metric"}
        self.metrics.setdefault(service, {})[metric] = value
        return {"status": 201, "service": service, "metric": metric, "value": value}

    def evaluate_alerts(self, service):
        """Return alerts for the latest metrics of one service."""
        alerts = []
        for metric, value in self.metrics.get(service, {}).items():
            warning, critical = THRESHOLDS[metric]
            if value >= critical:
                alerts.append({"service": service, "metric": metric,
                               "value": value, "severity": "critical"})
            elif value >= warning:
                alerts.append({"service": service, "metric": metric,
                               "value": value, "severity": "warning"})
        return alerts

    def record_health_check(self, service, passed):
        self.checks.setdefault(service, []).append(bool(passed))
        return {"status": 201, "service": service, "checks": len(self.checks[service])}

    def uptime_percent(self, service):
        results = self.checks.get(service, [])
        if not results:
            return None
        return round(100.0 * sum(results) / len(results), 2)

    def health_summary(self, services):
        summary = {}
        for service in services:
            alerts = self.evaluate_alerts(service)
            if any(a["severity"] == "critical" for a in alerts):
                status = "critical"
            elif alerts:
                status = "warning"
            else:
                status = "healthy"
            summary[service] = {
                "status": status,
                "alerts": len(alerts),
                "uptime_percent": self.uptime_percent(service),
            }
        return summary
