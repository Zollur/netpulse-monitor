import pytest

from netpulse.incident_service import IncidentService
from netpulse.models import Incident, IncidentSeverity, IncidentStatus, User, UserRole


def _make_incident(incident_id: str = "INC-001") -> Incident:
    return Incident(
        incident_id=incident_id,
        node_id="NODE-01",
        title="Router offline",
        severity=IncidentSeverity.CRITICAL,
    )


class TestIncidentService:
    def test_should_acknowledge_incident_when_user_is_engineer(self):
        # Arrange
        service = IncidentService()
        service.add_incident(_make_incident("INC-101"))
        engineer = User(user_id="U-1", full_name="Олег Коваленко", email="eng@chdtu.edu.ua", role=UserRole.ENGINEER)

        # Act
        updated = service.acknowledge_incident("INC-101", engineer)

        # Assert
        assert updated.status == IncidentStatus.IN_PROGRESS
        assert updated.assigned_to == "U-1"

    def test_should_raise_permissionerror_when_manager_acknowledges_incident(self):
        # Arrange
        service = IncidentService()
        service.add_incident(_make_incident("INC-102"))
        manager = User(user_id="U-2", full_name="Ірина Мельник", email="mgr@chdtu.edu.ua", role=UserRole.MANAGER)

        # Act & Assert
        with pytest.raises(PermissionError):
            service.acknowledge_incident("INC-102", manager)

    def test_should_escalate_and_resolve_incident_with_valid_note(self):
        # Arrange
        service = IncidentService()
        service.add_incident(_make_incident("INC-103"))

        # Act
        escalated = service.escalate_incident("INC-103")
        resolved = service.resolve_incident("INC-103", "Замінено SFP-модуль на порту 4")

        # Assert
        assert escalated.status == IncidentStatus.RESOLVED
        assert resolved.resolved_at is not None
        assert service.list_open_incidents() == []

    def test_should_raise_valueerror_when_resolving_with_blank_note(self):
        # Arrange
        service = IncidentService()
        service.add_incident(_make_incident("INC-104"))

        # Act & Assert
        with pytest.raises(ValueError):
            service.resolve_incident("INC-104", "   ")

    def test_should_raise_keyerror_when_incident_does_not_exist(self):
        # Arrange
        service = IncidentService()

        # Act & Assert
        with pytest.raises(KeyError):
            service.escalate_incident("INC-999")
