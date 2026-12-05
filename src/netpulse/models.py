from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional


class NodeStatus(Enum):
    ONLINE = "ONLINE"
    DEGRADED = "DEGRADED"
    OFFLINE = "OFFLINE"


class IncidentSeverity(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class IncidentStatus(Enum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    ESCALATED = "ESCALATED"


class UserRole(Enum):
    ADMIN = "ADMIN"
    ENGINEER = "ENGINEER"
    MANAGER = "MANAGER"


@dataclass
class User:
    user_id: str
    full_name: str
    email: str
    role: UserRole

    def can_manage_nodes(self) -> bool:
        return self.role == UserRole.ADMIN

    def can_resolve_incidents(self) -> bool:
        return self.role in (UserRole.ADMIN, UserRole.ENGINEER)


@dataclass
class AlertRule:
    rule_id: str
    max_latency_ms: float = 150.0
    max_packet_loss_pct: float = 5.0
    consecutive_failures: int = 2

    def is_breached(self, latency_ms: float, packet_loss_pct: float) -> bool:
        return latency_ms > self.max_latency_ms or packet_loss_pct > self.max_packet_loss_pct


@dataclass
class NetworkNode:
    node_id: str
    hostname: str
    ip_address: str
    port: int
    alert_rule: AlertRule
    status: NodeStatus = NodeStatus.ONLINE
    failure_streak: int = 0

    def update_status(self, new_status: NodeStatus) -> None:
        self.status = new_status

    def reset_failures(self) -> None:
        self.failure_streak = 0


@dataclass
class HealthCheckResult:
    check_id: str
    latency_ms: float
    packet_loss_pct: float
    is_reachable: bool
    checked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def is_healthy(self, rule: AlertRule) -> bool:
        if not self.is_reachable:
            return False
        return not rule.is_breached(self.latency_ms, self.packet_loss_pct)


@dataclass
class Incident:
    incident_id: str
    node_id: str
    title: str
    severity: IncidentSeverity
    status: IncidentStatus = IncidentStatus.OPEN
    assigned_to: Optional[str] = None
    resolution_note: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    resolved_at: Optional[datetime] = None
