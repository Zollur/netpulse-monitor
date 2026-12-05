from unittest.mock import Mock

import pytest

from netpulse.models import (
    AlertRule,
    HealthCheckResult,
    IncidentSeverity,
    NetworkNode,
    NodeStatus,
)
from netpulse.monitor import AlertDispatcher, HealthMonitorService, calculate_severity


def _make_node(consecutive_failures: int = 2) -> NetworkNode:
    rule = AlertRule(
        rule_id="RULE-1",
        max_latency_ms=150.0,
        max_packet_loss_pct=5.0,
        consecutive_failures=consecutive_failures,
    )
    return NetworkNode(
        node_id="NODE-01",
        hostname="sw-core-01",
        ip_address="10.0.0.1",
        port=22,
        alert_rule=rule,
    )


class TestHealthMonitorService:
    def test_should_set_online_and_reset_streak_when_check_is_healthy(self):
        # Arrange
        dispatcher = Mock(spec=AlertDispatcher)
        service = HealthMonitorService(dispatcher=dispatcher)
        node = _make_node()
        node.failure_streak = 1
        node.status = NodeStatus.DEGRADED
        check = HealthCheckResult(check_id="CHK-1", latency_ms=25.0, packet_loss_pct=0.0, is_reachable=True)
        incidents = []

        # Act
        status, incident = service.evaluate_node(node, check, "admin@chdtu.edu.ua", incidents)

        # Assert
        assert status == NodeStatus.ONLINE
        assert node.failure_streak == 0
        assert incident is None
        dispatcher.send_alert.assert_not_called()

    def test_should_not_create_incident_when_single_failure_below_threshold(self):
        # Arrange
        dispatcher = Mock(spec=AlertDispatcher)
        service = HealthMonitorService(dispatcher=dispatcher)
        node = _make_node(consecutive_failures=3)
        check = HealthCheckResult(check_id="CHK-2", latency_ms=0.0, packet_loss_pct=100.0, is_reachable=False)
        incidents = []

        # Act
        status, incident = service.evaluate_node(node, check, "admin@chdtu.edu.ua", incidents)

        # Assert
        assert status == NodeStatus.DEGRADED
        assert node.failure_streak == 1
        assert incident is None
        dispatcher.send_alert.assert_not_called()

    def test_should_create_critical_incident_and_notify_when_node_offline_twice(self):
        # Arrange
        dispatcher = Mock(spec=AlertDispatcher)
        dispatcher.send_alert.return_value = True
        service = HealthMonitorService(dispatcher=dispatcher)
        node = _make_node(consecutive_failures=2)
        check1 = HealthCheckResult(check_id="CHK-3", latency_ms=0.0, packet_loss_pct=100.0, is_reachable=False)
        check2 = HealthCheckResult(check_id="CHK-4", latency_ms=0.0, packet_loss_pct=100.0, is_reachable=False)
        incidents = []

        # Act
        service.evaluate_node(node, check1, "admin@chdtu.edu.ua", incidents)
        status, incident = service.evaluate_node(node, check2, "admin@chdtu.edu.ua", incidents)

        # Assert
        assert status == NodeStatus.OFFLINE
        assert incident is not None
        assert incident.severity == IncidentSeverity.CRITICAL
        assert len(incidents) == 1
        dispatcher.send_alert.assert_called_once_with(incident, "admin@chdtu.edu.ua")

    def test_should_reuse_active_incident_without_duplicate_alert_when_already_open(self):
        # Arrange
        dispatcher = Mock(spec=AlertDispatcher)
        service = HealthMonitorService(dispatcher=dispatcher)
        node = _make_node(consecutive_failures=1)
        check = HealthCheckResult(check_id="CHK-5", latency_ms=0.0, packet_loss_pct=100.0, is_reachable=False)
        incidents = []
        service.evaluate_node(node, check, "admin@chdtu.edu.ua", incidents)
        dispatcher.send_alert.reset_mock()

        # Act
        status, reused_incident = service.evaluate_node(node, check, "admin@chdtu.edu.ua", incidents)

        # Assert
        assert status == NodeStatus.OFFLINE
        assert len(incidents) == 1
        assert reused_incident is incidents[0]
        dispatcher.send_alert.assert_not_called()

    def test_should_raise_valueerror_when_node_or_result_is_none(self):
        # Arrange
        service = HealthMonitorService()

        # Act & Assert
        with pytest.raises(ValueError):
            service.evaluate_node(None, None, "admin@chdtu.edu.ua", [])  # type: ignore[arg-type]

    def test_should_return_expected_severity_at_latency_boundaries(self):
        # Arrange & Act & Assert
        assert calculate_severity(350.0, 0.0) == IncidentSeverity.HIGH
        assert calculate_severity(160.0, 0.0) == IncidentSeverity.MEDIUM
        assert calculate_severity(150.0, 5.0) == IncidentSeverity.LOW
