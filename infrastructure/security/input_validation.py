"""StaticFlowAI Input Security Validation"""

import re
import os
from typing import Optional, List, Set, Pattern
from pathlib import Path, PurePath

from infrastructure.security.exceptions import (
    InputValidationError,
    PathTraversalError,
)
from infrastructure.security.config import security_settings


# ─── Dangerous Patterns ─────────────────────────────────────────────────

_DANGEROUS_INPUT_PATTERNS: List[Pattern] = [
    re.compile(r"<script[^>]*>.*?</script>", re.IGNORECASE | re.DOTALL),
    re.compile(r"javascript:", re.IGNORECASE),
    re.compile(r"on\w+\s*=", re.IGNORECASE),
    re.compile(r"eval\s*\(", re.IGNORECASE),
    re.compile(r"exec\s*\(", re.IGNORECASE),
    re.compile(r"<iframe[^>]*>", re.IGNORECASE),
]

_SQL_INJECTION_PATTERNS: List[Pattern] = [
    re.compile(r"(\bunion\b.*\bselect\b)", re.IGNORECASE),
    re.compile(r"(\bselect\b.*\bfrom\b.*\bwhere\b)", re.IGNORECASE),
    re.compile(r"(\bdrop\b.*\btable\b)", re.IGNORECASE),
    re.compile(r"(\bdelete\b.*\bfrom\b)", re.IGNORECASE),
    re.compile(r"(\binsert\b.*\binto\b)", re.IGNORECASE),
    re.compile(r"(--|;|/\*|\*/)", re.IGNORECASE),
]


class InputValidator:
    """Validates and sanitizes input for security concerns."""

    def __init__(
        self,
        max_length: Optional[int] = None,
        check_sql_injection: bool = False,
        check_xss: bool = False,
    ):
        self.max_length = max_length or security_settings.max_input_length
        self.check_sql_injection = check_sql_injection
        self.check_xss = check_xss

    def validate_string(
        self,
        value: str,
        field_name: str = "input",
        max_length: Optional[int] = None,
    ) -> str:
        """Validate a string input for security concerns.

        Returns the validated string if safe.
        Raises InputValidationError if unsafe.
        """
        if not isinstance(value, str):
            raise InputValidationError(
                message=f"{field_name} must be a string",
                field=field_name,
            )

        limit = max_length or self.max_length
        if len(value) > limit:
            raise InputValidationError(
                message=f"{field_name} exceeds maximum length of {limit} characters",
                field=field_name,
                details={"actual_length": len(value), "max_length": limit},
            )

        if self.check_xss and self._contains_xss(value):
            raise InputValidationError(
                message=f"{field_name} contains potentially dangerous XSS content",
                field=field_name,
            )

        if self.check_sql_injection and self._contains_sql_injection(value):
            raise InputValidationError(
                message=f"{field_name} contains potentially dangerous SQL content",
                field=field_name,
            )

        return value

    def _contains_xss(self, value: str) -> bool:
        """Check if value contains XSS patterns."""
        return any(pattern.search(value) for pattern in _DANGEROUS_INPUT_PATTERNS)

    def _contains_sql_injection(self, value: str) -> bool:
        """Check if value contains SQL injection patterns."""
        return any(pattern.search(value) for pattern in _SQL_INJECTION_PATTERNS)

    def validate_filename(self, filename: str) -> str:
        """Validate a filename for security concerns.

        Prevents path traversal, dangerous characters, and reserved names.
        """
        if not filename or not isinstance(filename, str):
            raise InputValidationError(
                message="Filename must be a non-empty string",
                field="filename",
            )

        if len(filename) > security_settings.max_filename_length:
            raise InputValidationError(
                message=f"Filename exceeds maximum length of {security_settings.max_filename_length} characters",
                field="filename",
            )

        # Reject path separators
        if "/" in filename or "\\" in filename:
            raise InputValidationError(
                message="Filename must not contain path separators",
                field="filename",
            )

        # Reject dangerous characters
        dangerous_chars = set('<>:"/|?\0')
        if any(c in dangerous_chars for c in filename):
            raise InputValidationError(
                message="Filename contains dangerous characters",
                field="filename",
            )

        # Reject reserved names (Windows/Unix)
        reserved = {
            "CON", "PRN", "AUX", "NUL",
            "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
            "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
            ".", "..",
        }
        name_without_ext = filename.rsplit(".", 1)[0] if "." in filename else filename
        if name_without_ext.upper() in reserved:
            raise InputValidationError(
                message=f"Filename '{name_without_ext}' is a reserved name",
                field="filename",
            )

        # Reject hidden files starting with dot (unless explicitly allowed)
        if filename.startswith(".") and len(filename) > 1:
            raise InputValidationError(
                message="Hidden files are not allowed",
                field="filename",
            )

        return filename

    def validate_file_extension(
        self, filename: str, allowed_extensions: Optional[List[str]] = None
    ) -> str:
        """Validate that a file has an allowed extension."""
        allowed = allowed_extensions or security_settings.allowed_file_extensions

        if not filename:
            raise InputValidationError(
                message="Filename cannot be empty",
                field="filename",
            )

        _, ext = os.path.splitext(filename)
        ext = ext.lower()

        if ext not in [e.lower() for e in allowed]:
            raise InputValidationError(
                message=f"File extension '{ext}' is not allowed",
                field="filename",
                details={"allowed_extensions": allowed},
            )

        return filename

    def validate_payload_size(
        self, size: int, max_size: Optional[int] = None
    ) -> int:
        """Validate that a payload size is within limits."""
        limit = max_size or security_settings.max_request_size
        if size > limit:
            raise InputValidationError(
                message=f"Payload size {size} exceeds maximum of {limit} bytes",
                field="payload_size",
                details={"actual_size": size, "max_size": limit},
            )
        return size


# Default validator instance
default_validator = InputValidator()


def validate_input(
    value: str,
    field_name: str = "input",
    max_length: Optional[int] = None,
    check_sql_injection: bool = False,
    check_xss: bool = False,
) -> str:
    """Validate a string input for security concerns."""
    validator = InputValidator(
        max_length=max_length,
        check_sql_injection=check_sql_injection,
        check_xss=check_xss,
    )
    return validator.validate_string(value, field_name, max_length)


def validate_filename(filename: str) -> str:
    """Validate a filename for security concerns."""
    return default_validator.validate_filename(filename)


def validate_file_extension(
    filename: str, allowed_extensions: Optional[List[str]] = None
) -> str:
    """Validate a file extension."""
    return default_validator.validate_file_extension(filename, allowed_extensions)


def validate_payload_size(
    size: int, max_size: Optional[int] = None
) -> int:
    """Validate payload size."""
    return default_validator.validate_payload_size(size, max_size)