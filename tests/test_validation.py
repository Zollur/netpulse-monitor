import pytest

from netpulse.validation import (
    validate_email,
    validate_host,
    validate_latency_threshold,
    validate_port,
)


class TestValidation:
    def test_should_return_true_when_host_is_valid_ipv4(self):
        # Arrange
        host = "192.168.10.1"

        # Act
        result = validate_host(host)

        # Assert
        assert result is True

    def test_should_return_true_when_host_is_valid_hostname(self):
        # Arrange
        host = "core-router-01.chdtu.edu.ua"

        # Act
        result = validate_host(host)

        # Assert
        assert result is True

    def test_should_return_false_when_host_is_empty_or_invalid(self):
        # Arrange
        empty_host = "   "
        invalid_ip = "999.168.0.1"

        # Act & Assert
        assert validate_host(empty_host) is False
        assert validate_host(invalid_ip) is False

    def test_should_raise_typeerror_when_host_is_none(self):
        # Arrange
        invalid_input = None

        # Act & Assert
        with pytest.raises(TypeError):
            validate_host(invalid_input)  # type: ignore[arg-type]

    def test_should_validate_boundary_ports_correctly(self):
        # Arrange
        min_port = 1
        max_port = 65535
        zero_port = 0
        overflow_port = 65536

        # Act & Assert
        assert validate_port(min_port) is True
        assert validate_port(max_port) is True
        assert validate_port(zero_port) is False
        assert validate_port(overflow_port) is False
        assert validate_port(True) is False  # type: ignore[arg-type]

    def test_should_validate_latency_threshold_and_email(self):
        # Arrange
        valid_latency = 120.5
        zero_latency = 0
        valid_email = "admin@netpulse.local"
        bad_email = "admin-at-netpulse"

        # Act & Assert
        assert validate_latency_threshold(valid_latency) is True
        assert validate_latency_threshold(zero_latency) is False
        assert validate_email(valid_email) is True
        assert validate_email(bad_email) is False
