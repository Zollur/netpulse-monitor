from datetime import datetime, timezone
from typing import List

from netpulse.models import Incident, IncidentStatus, User


class IncidentService:
    """Service for managing the lifecycle of network incidents."""

    def __init__(self) -> None:
        self._incidents: List[Incident] = []
        self.audit_log: List[str] = []

    def add_incident(self, incident: Incident) -> None:
        self._incidents.append(incident)
        self.audit_log.append(f"CREATED {incident.incident_id}: {incident.title}")

    def acknowledge_incident(self, incident_id: str, engineer: User) -> Incident:
        if not engineer.can_resolve_incidents():
            raise PermissionError("User does not have permission to handle incidents")
        incident = self._find_by_id(incident_id)
        if incident.status == IncidentStatus.RESOLVED:
            raise ValueError("Cannot acknowledge an already resolved incident")
        incident.status = IncidentStatus.IN_PROGRESS
        incident.assigned_to = engineer.user_id
        self.audit_log.append(f"ACKNOWLEDGED {incident_id} by {engineer.full_name}")
        return incident

    def escalate_incident(self, incident_id: str) -> Incident:
        incident = self._find_by_id(incident_id)
        if incident.status == IncidentStatus.RESOLVED:
            raise ValueError("Cannot escalate a resolved incident")
        incident.status = IncidentStatus.ESCALATED
        self.audit_log.append(f"ESCALATED {incident_id}")
        return incident

    def resolve_incident(self, incident_id: str, resolution_note: str) -> Incident:
        incident = self._find_by_id(incident_id)
        incident.status = IncidentStatus.RESOLVED
        incident.resolution_note = resolution_note
        incident.resolved_at = datetime.now(timezone.utc)
        self.audit_log.append(f"RESOLVED {incident_id}: {resolution_note}")
        return incident

    def list_open_incidents(self) -> List[Incident]:
        return [inc for inc in self._incidents if inc.status != IncidentStatus.RESOLVED]

    def _find_by_id(self, incident_id: str) -> Incident:
        for inc in self._incidents:
            if inc.incident_id == incident_id:
                return inc
        raise KeyError(f"Incident {incident_id} not found")
