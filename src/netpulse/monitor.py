import uuid
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from netpulse.models import (
    HealthCheckResult,
    Incident,
    IncidentSeverity,
    IncidentStatus,
    NetworkNode,
    NodeStatus,
)

HIGH_LATENCY_MS = 300.0
MEDIUM_LATENCY_MS = 150.0
HIGH_PACKET_LOSS_PCT = 20.0
MEDIUM_PACKET_LOSS_PCT = 5.0
DEFAULT_WEBHOOK_URL = "https://hooks.netpulse.local/alerts"


class AlertDispatcher(ABC):
    """Abstract interface for sending incident notifications (DIP)."""

    @abstractmethod
    def send_alert(self, incident: Incident, recipient: str) -> bool:
        """Dispatch an alert for an incident to a recipient."""


class WebhookAlertDispatcher(AlertDispatcher):
    """Concrete alert dispatcher that records sent notifications."""

    def __init__(self, webhook_url: str = DEFAULT_WEBHOOK_URL) -> None:
        self.webhook_url = webhook_url
        self.sent_messages: List[Tuple[str, str]] = []

    def send_alert(self, incident: Incident, recipient: str) -> bool:
        if not recipient or not self.webhook_url:
            return False
        self.sent_messages.append((recipient, f"[{incident.severity.value}] {incident.title}"))
        return True


def calculate_severity(latency_ms: float, packet_loss_pct: float) -> IncidentSeverity:
    """Determine incident severity using named SLA threshold constants."""
    if latency_ms > HIGH_LATENCY_MS or packet_loss_pct > HIGH_PACKET_LOSS_PCT:
        return IncidentSeverity.HIGH
    if latency_ms > MEDIUM_LATENCY_MS or packet_loss_pct > MEDIUM_PACKET_LOSS_PCT:
        return IncidentSeverity.MEDIUM
    return IncidentSeverity.LOW


class HealthMonitorService:
    """Evaluates node health checks and triggers alerts on confirmed SLA breaches."""

    def __init__(self, dispatcher: Optional[AlertDispatcher] = None) -> None:
        self._dispatcher = dispatcher or WebhookAlertDispatcher()

    def evaluate_node(
        self,
        node: NetworkNode,
        result: HealthCheckResult,
        admin_email: str,
        existing_incidents: List[Incident],
    ) -> Tuple[NodeStatus, Optional[Incident]]:
        if node is None or result is None:
            raise ValueError("Node and health check result must not be None")

        if result.is_healthy(node.alert_rule):
            node.reset_failures()
            node.update_status(NodeStatus.ONLINE)
            return node.status, None

        return self._handle_unhealthy_check(node, result, admin_email, existing_incidents)

    def _handle_unhealthy_check(
        self,
        node: NetworkNode,
        result: HealthCheckResult,
        admin_email: str,
        existing_incidents: List[Incident],
    ) -> Tuple[NodeStatus, Optional[Incident]]:
        node.failure_streak += 1
        target_status = NodeStatus.DEGRADED if result.is_reachable else NodeStatus.OFFLINE

        if node.failure_streak < node.alert_rule.consecutive_failures:
            node.update_status(NodeStatus.DEGRADED)
            return node.status, None

        node.update_status(target_status)
        active = self._find_active_incident(node.node_id, existing_incidents)
        if active is not None:
            return node.status, active

        incident = self._build_incident(node, result)
        existing_incidents.append(incident)
        self._dispatcher.send_alert(incident, admin_email)
        return node.status, incident

    @staticmethod
    def _find_active_incident(node_id: str, incidents: List[Incident]) -> Optional[Incident]:
        for inc in incidents:
            if inc.node_id == node_id and inc.status != IncidentStatus.RESOLVED:
                return inc
        return None

    @staticmethod
    def _build_incident(node: NetworkNode, result: HealthCheckResult) -> Incident:
        if not result.is_reachable:
            severity = IncidentSeverity.CRITICAL
            title = f"Node {node.hostname} ({node.ip_address}) is OFFLINE"
        else:
            severity = calculate_severity(result.latency_ms, result.packet_loss_pct)
            title = f"SLA breach on {node.hostname}: latency={result.latency_ms}ms"
        return Incident(
            incident_id=f"INC-{uuid.uuid4().hex[:6].upper()}",
            node_id=node.node_id,
            title=title,
            severity=severity,
        )


def process_health_check_and_alert(
    node: NetworkNode,
    result: HealthCheckResult,
    admin_email: str,
    existing_incidents: List[Incident],
    dispatcher: Optional[AlertDispatcher] = None,
) -> Tuple[NodeStatus, Optional[Incident]]:
    """Backward-compatible entry point delegating to HealthMonitorService."""
    service = HealthMonitorService(dispatcher=dispatcher)
    return service.evaluate_node(node, result, admin_email, existing_incidents)
