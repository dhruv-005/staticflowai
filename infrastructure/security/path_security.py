"""StaticFlowAI Path and File Security"""

import os
import re
from typing import Optional, List, Set, Tuple
from pathlib import Path, PurePath

from infrastructure.security.exceptions import PathTraversalError, InputValidationError


class PathSecurityValidator:
    """Validates file paths for security concerns."""

    def __init__(
        self,
        allowed_base_dirs: Optional[List[str]] = None,
        prevent_traversal: bool = True,
        prevent_symlinks: bool = True,
    ):
        self.allowed_base_dirs: Set[str] = set(allowed_base_dirs or [])
        self.prevent_traversal = prevent_traversal
        self.prevent_symlinks = prevent_symlinks

    def validate_path(self, path: str) -> str:
        """Validate a file path for security concerns.

        Returns the normalized path if safe.
        Raises PathTraversalError if unsafe.
        """
        if not path or not isinstance(path, str):
            raise InputValidationError(
                message="Path must be a non-empty string",
                field="path",
            )

        # Normalize the path
        normalized = os.path.normpath(path)

        # Check for path traversal
        if self.prevent_traversal and self._has_traversal(normalized):
            raise PathTraversalError(
                message="Path traversal attempt detected",
                path=normalized,
            )

        # Check for symlink escapes (just validate the normalized path string)
        if self.prevent_symlinks and self._has_symlink_escape(normalized):
            raise PathTraversalError(
                message="Path contains symlink escape attempt",
                path=normalized,
            )

        # Check against allowed base directories
        if self.allowed_base_dirs:
            is_allowed = any(
                normalized.startswith(os.path.abspath(base_dir))
                for base_dir in self.allowed_base_dirs
            )
            if not is_allowed:
                raise InputValidationError(
                    message=f"Path is not within allowed base directories: {self.allowed_base_dirs}",
                    field="path",
                    details={"path": normalized, "allowed_base_dirs": self.allowed_base_dirs},
                )

        return normalized

    def _has_traversal(self, path: str) -> bool:
        """Check for path traversal patterns."""
        # Check for .. components
        parts = Path(path).parts
        return ".." in parts or any(part.startswith("..") for part in parts)

    def _has_symlink_escape(self, path: str) -> bool:
        """Check for symlink escape patterns."""
        # Look for common symlink bypass patterns
        dangerous_patterns = ["/proc/", "/sys/", "/etc/passwd", "/etc/shadow"]
        return any(pattern in path for pattern in dangerous_patterns)

    def is_absolute(self, path: str) -> bool:
        """Check if a path is absolute."""
        return os.path.isabs(path)

    def is_relative(self, path: str) -> bool:
        """Check if a path is relative."""
        return not os.path.isabs(path)


# Default path security validator
default_path_validator = PathSecurityValidator()


def validate_file_path(path: str) -> str:
    """Validate a file path for security concerns."""
    return default_path_validator.validate_path(path)


def validate_absolute_file_path(path: str, allowed_base_dirs: Optional[List[str]] = None) -> str:
    """Validate an absolute file path within allowed directories."""
    validator = PathSecurityValidator(allowed_base_dirs=allowed_base_dirs)
    if not os.path.isabs(path):
        raise InputValidationError(
            message="Path must be absolute",
            field="path",
        )
    return validator.validate_path(path)


def sanitize_filename(filename: str) -> str:
    """Sanitize a filename for safe filesystem usage."""
    # Remove dangerous characters
    dangerous_chars = '<>:"/|?\0'
    for c in dangerous_chars:
        filename = filename.replace(c, "_")

    # Collapse multiple underscores
    while "__" in filename:
        filename = filename.replace("__", "_")

    # Ensure filename is not empty after sanitization
    if not filename:
        filename = "file"

    return filename