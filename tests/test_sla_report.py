import pytest

from netpulse.models import AlertRule, HealthCheckResult
from netpulse.sla_report import calculate_uptime_percentage, export_sla_to_csv, generate_sla_summary


class TestSlaReport:
    def test_should_calculate_100_percent_uptime_when_all_checks_healthy(self):
        # Arrange
        rule = AlertRule(rule_id="R-1", max_latency_ms=100.0, max_packet_loss_pct=2.0)
        checks = [
            HealthCheckResult(check_id="1", latency_ms=20.0, packet_loss_pct=0.0, is_reachable=True),
            HealthCheckResult(check_id="2", latency_ms=45.0, packet_loss_pct=0.5, is_reachable=True),
        ]

        # Act
        uptime = calculate_uptime_percentage(checks, rule)

        # Assert
        assert uptime == 100.0

    def test_should_calculate_partial_uptime_when_some_checks_fail(self):
        # Arrange
        rule = AlertRule(rule_id="R-1", max_latency_ms=100.0, max_packet_loss_pct=2.0)
        checks = [
            HealthCheckResult(check_id="1", latency_ms=20.0, packet_loss_pct=0.0, is_reachable=True),
            HealthCheckResult(check_id="2", latency_ms=180.0, packet_loss_pct=0.0, is_reachable=True),
            HealthCheckResult(check_id="3", latency_ms=0.0, packet_loss_pct=100.0, is_reachable=False),
            HealthCheckResult(check_id="4", latency_ms=30.0, packet_loss_pct=0.0, is_reachable=True),
        ]

        # Act
        uptime = calculate_uptime_percentage(checks, rule)

        # Assert
        assert uptime == 50.0

    def test_should_raise_valueerror_when_checks_list_is_empty(self):
        # Arrange
        rule = AlertRule(rule_id="R-1")

        # Act & Assert
        with pytest.raises(ValueError):
            calculate_uptime_percentage([], rule)

    def test_should_generate_summary_and_export_csv(self):
        # Arrange
        rule = AlertRule(rule_id="R-1", max_latency_ms=100.0, max_packet_loss_pct=2.0)
        node_checks = {
            "NODE-01": [
                HealthCheckResult(check_id="1", latency_ms=15.0, packet_loss_pct=0.0, is_reachable=True),
            ]
        }

        # Act
        summary = generate_sla_summary(node_checks, rule)
        csv_output = export_sla_to_csv(summary)

        # Assert
        assert summary == {"NODE-01": 100.0}
        assert "node_id,uptime_percent" in csv_output
        assert "NODE-01,100.00" in csv_output
