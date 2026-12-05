import ipaddress
import re

HOSTNAME_REGEX = re.compile(
    r"^(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*"
    r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$"
)
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


def validate_host(host: str) -> bool:
    """Validate an IPv4 address or RFC-compliant hostname."""
    if not isinstance(host, str):
        raise TypeError("Host must be a string")
    cleaned = host.strip()
    if not cleaned:
        return False
    try:
        ipaddress.IPv4Address(cleaned)
        return True
    except ValueError:
        # Reject dotted-numeric strings (e.g., 999.168.0.1) or all-numeric TLDs
        labels = cleaned.split(".")
        if labels[-1].isdigit():
            return False
        return bool(HOSTNAME_REGEX.match(cleaned))


def validate_port(port: int) -> bool:
    """Validate TCP/UDP port number within 1..65535."""
    if isinstance(port, bool) or not isinstance(port, int):
        return False
    return 1 <= port <= 65535


def validate_latency_threshold(latency_ms: float) -> bool:
    """Validate SLA latency threshold in milliseconds."""
    if isinstance(latency_ms, bool) or not isinstance(latency_ms, (int, float)):
        return False
    return 0 < latency_ms <= 60000


def validate_email(email: str) -> bool:
    """Validate recipient email address format."""
    if not isinstance(email, str):
        raise TypeError("Email must be a string")
    cleaned = email.strip()
    if not cleaned or len(cleaned) > 254:
        return False
    return bool(EMAIL_REGEX.match(cleaned))
