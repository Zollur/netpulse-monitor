import uuid
from typing import List, Optional, Tuple

from netpulse.models import (
    HealthCheckResult,
    Incident,
    IncidentSeverity,
    IncidentStatus,
    NetworkNode,
    NodeStatus,
)


class WebhookAlertDispatcher:
    """Concrete alert dispatcher that records sent notifications."""

    def __init__(self, webhook_url: str) -> None:
        self.webhook_url = webhook_url
        self.sent_messages: List[Tuple[str, str]] = []

    def send_alert(self, incident: Incident, recipient: str) -> bool:
        if not recipient or not self.webhook_url:
            return False
        self.sent_messages.append((recipient, f"[{incident.severity.value}] {incident.title}"))
        return True


def process_health_check_and_alert(
    node: NetworkNode,
    result: HealthCheckResult,
    admin_email: str,
    existing_incidents: List[Incident],
) -> Tuple[NodeStatus, Optional[Incident]]:
    if node is not None and result is not None:
        if not result.is_reachable:
            node.failure_streak += 1
            if node.failure_streak >= node.alert_rule.consecutive_failures:
                node.update_status(NodeStatus.OFFLINE)
                active = None
                for inc in existing_incidents:
                    if inc.node_id == node.node_id and inc.status != IncidentStatus.RESOLVED:
                        active = inc
                        break
                if active is None:
                    severity = IncidentSeverity.CRITICAL
                    incident = Incident(
                        incident_id=f"INC-{uuid.uuid4().hex[:6].upper()}",
                        node_id=node.node_id,
                        title=f"Node {node.hostname} ({node.ip_address}) is OFFLINE",
                        severity=severity,
                    )
                    existing_incidents.append(incident)
                    dispatcher = WebhookAlertDispatcher("https://hooks.netpulse.local/alerts")
                    dispatcher.send_alert(incident, admin_email)
                    return node.status, incident
                return node.status, active
            else:
                node.update_status(NodeStatus.DEGRADED)
                return node.status, None
        else:
            if result.latency_ms > node.alert_rule.max_latency_ms or result.packet_loss_pct > node.alert_rule.max_packet_loss_pct:
                node.failure_streak += 1
                node.update_status(NodeStatus.DEGRADED)
                if result.latency_ms > 300.0 or result.packet_loss_pct > 20.0:
                    severity = IncidentSeverity.HIGH
                elif result.latency_ms > 150.0 or result.packet_loss_pct > 5.0:
                    severity = IncidentSeverity.MEDIUM
                else:
                    severity = IncidentSeverity.LOW
                if node.failure_streak >= node.alert_rule.consecutive_failures:
                    incident = Incident(
                        incident_id=f"INC-{uuid.uuid4().hex[:6].upper()}",
                        node_id=node.node_id,
                        title=f"SLA breach on {node.hostname}: latency={result.latency_ms}ms",
                        severity=severity,
                    )
                    existing_incidents.append(incident)
                    dispatcher = WebhookAlertDispatcher("https://hooks.netpulse.local/alerts")
                    dispatcher.send_alert(incident, admin_email)
                    return node.status, incident
                return node.status, None
            else:
                node.reset_failures()
                node.update_status(NodeStatus.ONLINE)
                return node.status, None
    raise ValueError("Node and health check result must not be None")
