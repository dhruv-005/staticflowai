"""StaticFlowAI Structured Monitoring Logging"""

import json
import logging
import sys
from typing import Any, Dict, Optional
from threading import Lock

from infrastructure.monitoring.config import monitoring_settings
from infrastructure.security.secrets import sanitize_log, sanitize_dict


# ─── Log Record Format ─────────────────────────────────────────────────

class StructuredLogRecord:
    """Enhanced log record with structured metadata."""

    def __init__(
        self,
        message: str,
        level: str = "INFO",
        logger_name: str = "",
        timestamp: Optional[str] = None,
        correlation_id: Optional[str] = None,
        service_name: Optional[str] = None,
        component: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        exception: Optional[Any] = None,
    ):
        self.message = message
        self.level = level
        self.logger_name = logger_name
        self.timestamp = timestamp or self._get_iso_timestamp()
        self.correlation_id = correlation_id
        self.service_name = service_name or monitoring_settings.service_name
        self.component = component
        self.metadata = sanitize_dict(metadata or {})
        self.exception = exception

    def _get_iso_timestamp(self) -> str:
        """Get ISO format timestamp."""
        from datetime import datetime, timezone
        return datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        record: Dict[str, Any] = {
            "level": self.level,
            "message": self.message,
            "logger": self.logger_name,
            "timestamp": self.timestamp,
            "service": self.service_name,
        }

        if self.correlation_id:
            record["correlation_id"] = self.correlation_id
        if self.component:
            record["component"] = self.component
        if self.metadata:
            record["metadata"] = self.metadata
        if self.exception:
            record["exception"] = {
                "type": type(self.exception).__name__,
                "message": str(self.exception),
            }

        return record


# ─── Structured Logger ─────────────────────────────────────────────────

class StructuredLogger:
    """Structured logger with correlation ID support and secret redaction."""

    def __init__(self, name: str = ""):
        self.logger = logging.getLogger(name or monitoring_settings.service_name)
        self.logger.setLevel(getattr(logging, monitoring_settings.log_level))
        self._correlation_id_context: Optional[str] = None
        self._lock = Lock()

        # Add structured handler if not already present
        if not any(
            "StructuredHandler" in h.__class__.__name__
            for h in self.logger.handlers
        ):
            handler = _StructuredHandler()
            handler.setFormatter(_LogFormatter())
            self.logger.addHandler(handler)

    def _set_correlation_id(self, correlation_id: str) -> None:
        """Set the correlation ID for the current context."""
        self._correlation_id_context = correlation_id

    def _get_correlation_id(self) -> Optional[str]:
        """Get the current correlation ID."""
        return self._correlation_id_context

    def debug(self, message: str, component: Optional[str] = None, **metadata: Any) -> None:
        """Log a debug message."""
        self._log("DEBUG", message, component=component, **metadata)

    def info(self, message: str, component: Optional[str] = None, **metadata: Any) -> None:
        """Log an info message."""
        self._log("INFO", message, component=component, **metadata)

    def warning(self, message: str, component: Optional[str] = None, **metadata: Any) -> None:
        """Log a warning message."""
        self._log("WARNING", message, component=component, **metadata)

    def error(self, message: str, component: Optional[str] = None, **metadata: Any) -> None:
        """Log an error message."""
        self._log("ERROR", message, component=component, **metadata)

    def critical(self, message: str, component: Optional[str] = None, **metadata: Any) -> None:
        """Log a critical message."""
        self._log("CRITICAL", message, component=component, **metadata)

    def _log(self, level: str, message: str, component: Optional[str] = None, **metadata: Any) -> None:
        """Internal log method with correlation ID and sanitization."""
        # Sanitize metadata to remove secrets
        sanitized_metadata = sanitize_dict(metadata)

        # Add correlation ID if set
        correlation_id = self._correlation_id_context

        # Create structured record
        record = StructuredLogRecord(
            message=message,
            level=level,
            logger_name=self.logger.name,
            correlation_id=correlation_id,
            service_name=monitoring_settings.service_name,
            component=component,
            metadata=sanitized_metadata,
        )

        # Log at appropriate level
        log_method = getattr(self.logger, level.lower(), self.logger.info)
        log_kwargs: Dict[str, Any] = {}

        # Add structured record as extra
        if hasattr(self.logger, "structured_record"):
            log_kwargs["structured_record"] = record
        else:
            # Include as part of the message for compatibility
            log_kwargs["extra"] = {"structured_record": record}

        log_method(message, **log_kwargs)

    def set_correlation_id(self, correlation_id: str) -> None:
        """Set correlation ID for subsequent log entries."""
        with self._lock:
            self._correlation_id_context = correlation_id

    def clear_correlation_id(self) -> None:
        """Clear the correlation ID context."""
        with self._lock:
            self._correlation_id_context = None


# ─── Log Formatter ─────────────────────────────────────────────────────

class _LogFormatter(logging.Formatter):
    """Formatter that outputs structured log records as JSON."""

    def format(self, record: logging.LogRecord) -> str:
        """Format the log record as a JSON string."""
        # Build the structured record
        structured = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S.%fZ"),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }

        # Add correlation ID if available
        if hasattr(record, "structured_record") and record.structured_record:
            sr = record.structured_record
            structured["correlation_id"] = sr.correlation_id
            structured["service"] = sr.service_name
            if sr.component:
                structured["component"] = sr.component
            if sr.metadata:
                structured["metadata"] = sr.metadata
            if sr.exception:
                structured["exception"] = sr.exception

        return json.dumps(structured, ensure_ascii=False)


# ─── Handler ───────────────────────────────────────────────────────────

class _StructuredHandler(logging.Handler):
    """Handler that outputs structured JSON logs to stderr."""

    def emit(self, record: logging.LogRecord) -> None:
        """Emit a structured log record."""
        try:
            formatter = _LogFormatter()
            log_json = formatter.format(record)
            # Output to stderr as JSON
            sys.stderr.write(log_json + "\n")
            sys.stderr.flush()
        except Exception:
            # Fallback to default handling
            self.handleError(record)


# ─── Global Logger Instance ────────────────────────────────────────────

_default_logger: Optional[StructuredLogger] = None


def get_structured_logger(name: str = "") -> StructuredLogger:
    """Get the global structured logger instance."""
    global _default_logger
    if _default_logger is None:
        _default_logger = StructuredLogger(name)
    return _default_logger


def set_correlation_id(correlation_id: str) -> None:
    """Set correlation ID for the global logger."""
    if _default_logger:
        _default_logger.set_correlation_id(correlation_id)


def clear_correlation_id() -> None:
    """Clear correlation ID for the global logger."""
    if _default_logger:
        _default_logger.clear_correlation_id()


# Convenience functions
def debug(message: str, component: Optional[str] = None, **metadata: Any) -> None:
    """Log a debug message."""
    get_structured_logger().debug(message, component=component, **metadata)


def info(message: str, component: Optional[str] = None, **metadata: Any) -> None:
    """Log an info message."""
    get_structured_logger().info(message, component=component, **metadata)


def warning(message: str, component: Optional[str] = None, **metadata: Any) -> None:
    """Log a warning message."""
    get_structured_logger().warning(message, component=component, **metadata)


def error(message: str, component: Optional[str] = None, **metadata: Any) -> None:
    """Log an error message."""
    get_structured_logger().error(message, component=component, **metadata)


def critical(message: str, component: Optional[str] = None, **metadata: Any) -> None:
    """Log a critical message."""
    get_structured_logger().critical(message, component=component, **metadata)