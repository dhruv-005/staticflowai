"""StaticFlowAI Secret Protection"""

import re
import hashlib
from typing import Optional, Dict, Any, List, Set
from dataclasses import dataclass

from infrastructure.security.exceptions import SecretExposureError


@dataclass
class SecretMatch:
    """Represents a detected secret match in text."""

    pattern: str
    match: str
    position: int
    redacted: str


class SecretRedactor:
    """Redacts secrets from text for safe logging and error serialization."""

    def __init__(
        self,
        patterns: Optional[List[str]] = None,
        placeholder: str = "[REDACTED]",
    ):
        self.patterns = patterns or []
        self.placeholder = placeholder
        self._compiled: List[re.Pattern] = []
        self._compile_patterns()

    def _compile_patterns(self) -> None:
        """Compile all regex patterns."""
        for pattern in self.patterns:
            try:
                self._compiled.append(re.compile(pattern))
            except re.error:
                # Skip invalid patterns silently
                pass

    def add_pattern(self, pattern: str) -> None:
        """Add a new secret detection pattern."""
        self.patterns.append(pattern)
        try:
            self._compiled.append(re.compile(pattern))
        except re.error:
            pass

    def redact(self, text: str) -> str:
        """Redact all detected secrets in text."""
        if not text:
            return text

        result = text
        for compiled in self._compiled:
            result = compiled.sub(self.placeholder, result)
        return result

    def detect(self, text: str) -> List[SecretMatch]:
        """Detect all secret matches in text without redacting."""
        if not text:
            return []

        matches: List[SecretMatch] = []
        for compiled in self._compiled:
            for match in compiled.finditer(text):
                matches.append(
                    SecretMatch(
                        pattern=compiled.pattern,
                        match=match.group(),
                        position=match.start(),
                        redacted=self.placeholder,
                    )
                )
        return matches

    def contains_secret(self, text: str) -> bool:
        """Check if text contains any detected secrets."""
        return len(self.detect(text)) > 0


class SecretHasher:
    """Hashes secrets for secure storage and comparison."""

    @staticmethod
    def hash_secret(secret: str) -> str:
        """Hash a secret value using SHA-256."""
        return hashlib.sha256(secret.encode("utf-8")).hexdigest()

    @staticmethod
    def hash_api_key(api_key: str) -> str:
        """Hash an API key for secure storage."""
        return SecretHasher.hash_secret(api_key)

    @staticmethod
    def mask_secret(secret: str, show_last: int = 4) -> str:
        """Mask a secret value, showing only the last N characters."""
        if not secret:
            return ""
        if len(secret) <= show_last:
            return "*" * len(secret)
        return "*" * (len(secret) - show_last) + secret[-show_last:]

    @staticmethod
    def mask_api_key(api_key: str) -> str:
        """Mask an API key for safe display."""
        return SecretHasher.mask_secret(api_key, show_last=8)

    @staticmethod
    def mask_database_url(url: str) -> str:
        """Mask credentials in a database URL."""
        if not url or "://" not in url:
            return "[REDACTED]"

        scheme, rest = url.split("://", 1)

        if "@" in rest:
            userinfo, hostpart = rest.split("@", 1)
            return f"{scheme}://***:***@{hostpart}"
        return f"{scheme}://{hostpart}"


class LogSanitizer:
    """Sanitizes log messages to prevent secret leakage."""

    def __init__(self, redactor: Optional[SecretRedactor] = None):
        self.redactor = redactor or SecretRedactor()

    def sanitize(self, message: str) -> str:
        """Sanitize a log message by redacting secrets."""
        if not message:
            return message
        return self.redactor.redact(message)

    def sanitize_dict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize a dictionary by redacting secret values."""
        if not data:
            return data

        sanitized: Dict[str, Any] = {}
        secret_keys = {
            "password", "passwd", "pwd", "secret", "api_key", "apikey",
            "access_token", "refresh_token", "token", "private_key",
            "client_secret", "auth_token", "session_token",
        }

        for key, value in data.items():
            key_lower = key.lower()
            if any(sk in key_lower for sk in secret_keys):
                if isinstance(value, str) and value:
                    sanitized[key] = SecretHasher.mask_secret(value)
                else:
                    sanitized[key] = "[REDACTED]"
            elif isinstance(value, str):
                sanitized[key] = self.redactor.redact(value)
            elif isinstance(value, dict):
                sanitized[key] = self.sanitize_dict(value)
            else:
                sanitized[key] = value

        return sanitized


# Default instances
default_redactor = SecretRedactor()
default_hasher = SecretHasher()
default_sanitizer = LogSanitizer(default_redactor)


def redact_secret(text: str) -> str:
    """Redact secrets from text using default redactor."""
    return default_redactor.redact(text)


def detect_secret(text: str) -> List[SecretMatch]:
    """Detect secrets in text using default redactor."""
    return default_redactor.detect(text)


def contains_secret(text: str) -> bool:
    """Check if text contains secrets."""
    return default_redactor.contains_secret(text)


def hash_secret(secret: str) -> str:
    """Hash a secret value."""
    return default_hasher.hash_secret(secret)


def mask_secret(secret: str, show_last: int = 4) -> str:
    """Mask a secret value."""
    return default_hasher.mask_secret(secret, show_last)


def mask_api_key(api_key: str) -> str:
    """Mask an API key."""
    return default_hasher.mask_api_key(api_key)


def mask_database_url(url: str) -> str:
    """Mask credentials in a database URL."""
    return default_hasher.mask_database_url(url)


def sanitize_log(message: str) -> str:
    """Sanitize a log message."""
    return default_sanitizer.sanitize(message)


def sanitize_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    """Sanitize a dictionary for logging."""
    return default_sanitizer.sanitize_dict(data)