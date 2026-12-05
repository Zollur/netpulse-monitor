import csv
import io
from typing import Dict, List

from netpulse.models import AlertRule, HealthCheckResult


def calculate_uptime_percentage(checks: List[HealthCheckResult], rule: AlertRule) -> float:
    """Calculate node SLA availability percentage across recorded checks."""
    if not checks:
        raise ValueError("Cannot calculate uptime from an empty check list")
    healthy_count = sum(1 for check in checks if check.is_healthy(rule))
    return round((healthy_count / len(checks)) * 100.0, 2)


def generate_sla_summary(
    node_checks: Dict[str, List[HealthCheckResult]],
    rule: AlertRule,
) -> Dict[str, float]:
    """Return uptime percentage mapped by node_id."""
    return {
        node_id: calculate_uptime_percentage(checks, rule)
        for node_id, checks in node_checks.items()
    }


def export_sla_to_csv(summary: Dict[str, float]) -> str:
    """Serialize SLA summary dictionary into CSV text."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["node_id", "uptime_percent"])
    for node_id, uptime in summary.items():
        writer.writerow([node_id, f"{uptime:.2f}"])
    return buffer.getvalue()
