"""StaticFlowAI Security Audit Utilities"""

from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class SecurityAuditEvent:
    """Represents a security-relevant audit event."""

    id: str = field(default_factory=lambda: f"sec_{datetime.now(timezone.utc).timestamp()}")
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    event_type: str = field(default="")
    severity: str = field(default="medium")
    user_id: Optional[str] = field(default=None)
    session_id: Optional[str] = field(default=None)
    ip_address: Optional[str] = field(default=None)
    details: Dict[str, Any] = field(default_factory=dict)
    outcome: str = field(default="")  # allowed, blocked, failed
    action: Optional[str] = field(default=None)  # what action was taken


class SecurityAuditLogger:
    """Handles security audit event logging."""

    def __init__(self, enabled: bool = True):
        self.enabled = enabled

    def log_event(self, event: SecurityAuditEvent) -> None:
        """Log a security audit event."""
        if not self.enabled:
            return

        # In a real implementation, this would write to an audit log store
        # For now, format the event for safe serialization
        event_dict = {
            "id": event.id,
            "timestamp": event.timestamp,
            "event_type": event.event_type,
            "severity": event.severity,
            "user_id": event.user_id,
            "ip_address": event.ip_address,
            "outcome": event.outcome,
            "details": self._sanitize_details(event.details),
        }
        # Log at INFO level with structured format
        print(f"SECURITY AUDIT: {event_dict}")

    @staticmethod
    def _sanitize_details(details: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize audit event details to remove secrets."""
        sanitized = {}
        for key, value in details.items():
            key_lower = key.lower()
            if any(sk in key_lower for sk in ["password", "secret", "token", "key"]):
                if isinstance(value, str) and value:
                    sanitized[key] = "[REDACTED]"
                else:
                    sanitized[key] = value
            else:
                sanitized[key] = value
        return sanitized


# Default audit logger instance
default_audit_logger = SecurityAuditLogger()


def log_security_event(event: SecurityAuditEvent) -> None:
    """Log a security audit event using the default logger."""
    default_audit_logger.log_event(event)


@dataclass
class AuthenticationFailureEvent(SecurityAuditEvent):
    """Audit event for authentication failures."""

    event_type: str = "authentication_failure"
    reason: str = field(default="")
    attempted_credentials: Optional[Dict[str, Any]] = field(default=None)


def log_authentication_failure(
    user_id: Optional[str] = None,
    reason: str = "",
    ip_address: Optional[str] = None,
    attempted_credentials: Optional[Dict[str, Any]] = None,
) -> None:
    """Log an authentication failure event."""
    event = AuthenticationFailureEvent(
        user_id=user_id,
        reason=reason,
        ip_address=ip_address,
        attempted_credentials=attempted_credentials,
    )
    log_security_event(event)


@dataclass
class RateLimitViolationEvent(SecurityAuditEvent):
    """Audit event for rate limit violations."""

    event_type: str = "rate_limit_violation"
    limit: int = field(default=0)
    window: int = field(default=60)
    retry_after: Optional[int] = field(default=None)


def log_rate_limit_violation(
    user_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    limit: int = 0,
    window: int = 60,
    retry_after: Optional[int] = None,
) -> None:
    """Log a rate limit violation event."""
    event = RateLimitViolationEvent(
        user_id=user_id,
        ip_address=ip_address,
        limit=limit,
        window=window,
        retry_after=retry_after,
    )
    log_security_event(event)


@dataclass
class AuthorizationFailureEvent(SecurityAuditEvent):
    """Audit event for authorization failures."""

    event_type: str = "authorization_failure"
    resource: str = field(default="")
    required_role: str = field(default="")
    granted_role: str = field(default="")


def log_authorization_failure(
    user_id: Optional[str] = None,
    resource: str = "",
    required_role: str = "",
    granted_role: str = "",
    ip_address: Optional[str] = None,
) -> None:
    """Log an authorization failure event."""
    event = AuthorizationFailureEvent(
        user_id=user_id,
        resource=resource,
        required_role=required_role,
        granted_role=granted_role,
        ip_address=ip_address,
    )
    log_security_event(event)


@dataclass
class SecurityPolicyViolationEvent(SecurityAuditEvent):
    """Audit event for security policy violations."""

    event_type: str = "security_policy_violation"
    policy: str = field(default="")
    violated_rule: str = field(default="")


def log_security_policy_violation(
    policy: str,
    violated_rule: str,
    user_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    outcome: str = "blocked",
) -> None:
    """Log a security policy violation event."""
    event = SecurityPolicyViolationEvent(
        policy=policy,
        violated_rule=violated_rule,
        user_id=user_id,
        ip_address=ip_address,
        outcome=outcome,
    )
    log_security_event(event)


class SecurityAuditStore:
    """Abstract base class for audit event storage backends."""

    def store_event(self, event: SecurityAuditEvent) -> None:
        """Store a security audit event."""
        raise NotImplementedImplementedError("Subclasses must implement store_event")

    def get_events(
        self,
        event_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        user_id: Optional[str] = None,
    ) -> List[SecurityAuditEvent]:
        """Retrieve security audit events."""
        raise NotImplementedImplementedError("Subclasses must implement get_events")


# Default in-memory audit store for development
class InMemoryAuditStore(SecurityAuditStore):
    """In-memory storage for security audit events (development/testing)."""

    def __init__(self):
        self._events: List[SecurityAuditEvent] = []
        self._lock = __import__("threading").Lock()

    def store_event(self, event: SecurityAuditEvent) -> None:
        """Store a security audit event."""
        with self._lock:
            self._events.append(event)

    def get_events(
        self,
        event_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        user_id: Optional[str] = None,
    ) -> List[SecurityAuditEvent]:
        """Retrieve security audit events with filtering."""
        with self._lock:
            events = list(self._events)
            # Apply filters
            filtered = events
            if event_type:
                filtered = [e for e in filtered if e.event_type == event_type]
            if start_time:
                filtered = [e for e in filtered if datetime.fromisoformat(e.timestamp) >= start_time]
            if end_time:
                filtered = [e for e in filtered if datetime.fromisoformat(e.timestamp) <= end_time]
            if user_id:
                filtered = [e for e in filtered if e.user_id == user_id]
            return filtered


# Default in-memory audit store
default_audit_store = InMemoryAuditStore()


def get_audit_store() -> SecurityAuditStore:
    """Get the default audit store."""
    return default_audit_store