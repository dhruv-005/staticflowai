"""StaticFlowAI Error Monitoring"""
import threading
from collections import defaultdict

from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime, timezone
from infrastructure.monitoring.logging import get_structured_logger, error as log_error


@dataclass
class MonitoredError:
    """Represents a monitored error with metadata."""
    id: str = field(default_factory=lambda: f"err_{datetime.now(timezone.utc).timestamp()}")
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    component: str = ""
    exception_type: str = ""
    message: str = ""
    severity: str = "error"
    correlation_id: Optional[str] = None
    handled: bool = False
    context: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "component": self.component,
            "exception_type": self.exception_type,
            "message": self.message,
            "severity": self.severity,
            "correlation_id": self.correlation_id,
            "handled": self.handled,
            "context": self.context,
        }


class ErrorMonitor:
    """Monitor and track errors across the application."""

    def __init__(self):
        self._errors: List[MonitoredError] = []
        self._max_errors = 1000  # Keep last 1000 errors
        self._lock = threading.Lock()
        self._error_counts: Dict[str, int] = defaultdict(int)
        self._logger = get_structured_logger()

    def record(self, error: MonitoredError) -> None:
        """Record a monitored error."""
        with self._lock:
            # Add to errors list
            self._errors.append(error)

            # Trim to max
            if len(self._errors) > self._max_errors:
                self._errors = self._errors[-self._max_errors:]

            # Track error counts
            self._error_counts[error.exception_type] += 1

            # Log the error
            self._logger.error(
                f"Monitored error: {error.exception_type}: {error.message}",
                component=error.component,
                exception_type=error.exception_type,
                message=error.message,
                correlation_id=error.correlation_id,
                error_id=error.id,
                severity=error.severity,
                handled=error.handled,
                context=error.context,
            )

    def get_recent(self, limit: int = 100) -> List[MonitoredError]:
        """Get recent monitored errors."""
        with self._lock:
            return self._errors[-limit:] if limit > 0 else list(self._errors)

    def get_counts(self) -> Dict[str, int]:
        """Get error counts by type."""
        with self._lock:
            return dict(self._error_counts)

    def get_by_type(self, error_type: str, limit: int = 100) -> List[MonitoredError]:
        """Get errors of a specific type."""
        with self._lock:
            return [
                e for e in self._errors
                if e.exception_type == error_type
            ][:limit]


# Default error monitor instance
default_error_monitor = ErrorMonitor()


def record_error(error: MonitoredError) -> None:
    """Record a monitored error."""
    default_error_monitor.record(error)


def get_recent_errors(limit: int = 100) -> List[MonitoredError]:
    """Get recent monitored errors."""
    return default_error_monitor.get_recent(limit)


def get_error_counts() -> Dict[str, int]:
    """Get error counts by type."""
    return default_error_monitor.get_counts()


def get_errors_by_type(error_type: str, limit: int = 100) -> List[MonitoredError]:
    """Get errors of a specific type."""
    return default_error_monitor.get_by_type(error_type, limit)


def error(
    component: str,
    exception_type: str,
    message: str,
    severity: str = "error",
    correlation_id: Optional[str] = None,
    **context: Any,
) -> MonitoredError:
    """Create and record a monitored error."""
    error = MonitoredError(
        component=component,
        exception_type=exception_type,
        message=message,
        severity=severity,
        correlation_id=correlation_id,
        context=context,
    )
    record_error(error)
    return error