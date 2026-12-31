"""StaticFlowAI Structured Logging"""

import json
import logging
import sys
from typing import Any


class InterceptHandler(logging.Handler):
    """Intercept standard logging and output as structured JSON."""

    def emit(self, record: logging.LogRecord) -> None:
        # Get severity level name
        level = record.levelname

        # Build structured log event
        event: dict[str, Any] = {
            "time": self._format_time(record),
            "level": level,
            "level_num": record.levelno,
            "name": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "correlation_id": getattr(record, "correlation_id", None),
        }

        # Add extra fields, excluding standard logging attributes
        for key in record.__dict__:
            if key not in {
                "name", "msg", "args", "levelname", "levelno", "pathname",
                "filename", "module", "exc_info", "exc_text", "stack_info",
                "stack_level", "correlation_id", "message"
            }:
                event[key] = record.__dict__[key]

        # Output as JSON to stderr
        print(json.dumps(event), file=sys.stderr)

    def _format_time(self, record: logging.LogRecord) -> str:
        """Format the record timestamp."""
        try:
            return record.asctime
        except Exception:
            return record.created


def setup_logging() -> None:
    """Configure structured logging for the application."""
    # Remove default handlers
    root_logger = logging.getLogger()
    root_logger.handlers = []

    # Add intercept handler
    intercept_handler = InterceptHandler()
    root_logger.addHandler(intercept_handler)
    root_logger.setLevel(logging.INFO)

    # Configure specific loggers
    for logger_name in ["uvicorn", "uvicorn.error", "fastapi"]:
        logger = logging.getLogger(logger_name)
        logger.handlers = [intercept_handler]
        logger.setLevel(logging.INFO)


def get_logger(name: str) -> logging.Logger:
    """Get a logger with correlation ID support."""
    logger = logging.getLogger(name)
    return logger