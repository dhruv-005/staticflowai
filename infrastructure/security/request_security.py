"""StaticFlowAI Request Security"""

from typing import Optional, List, Dict, Any, Set
from urllib.parse import urlparse

from infrastructure.security.exceptions import SecurityPolicyViolation, SecurityHTTPException
from infrastructure.security.config import security_settings


class TrustedHostValidator:
    """Validates that request hosts are trusted."""

    def __init__(self, allowed_hosts: Optional[List[str]] = None):
        self.allowed_hosts: Set[str] = set(allowed_hosts or security_settings.allowed_hosts)

    def is_trusted(self, host: str) -> bool:
        """Check if a host is in the trusted hosts list."""
        if not host:
            return False

        # Strip port from host
        host_without_port = host.split(":")[0]

        # Check exact match
        if host_without_port in self.allowed_hosts:
            return True

        # Check wildcard match (e.g., *.example.com)
        for allowed in self.allowed_hosts:
            if allowed.startswith("*."):
                domain = allowed[2:]
                if host_without_port.endswith(domain) and host_without_port != domain:
                    return True

        return False

    def validate_host(self, host: str) -> str:
        """Validate a host is trusted, raise if not."""
        if not self.is_trusted(host):
            raise SecurityPolicyViolation(
                message=f"Host '{host}' is not in trusted hosts list",
                policy="trusted_host",
                details={"host": host, "allowed_hosts": sorted(self.allowed_hosts)},
            )
        return host

    def add_trusted_host(self, host: str) -> None:
        """Add a host to the trusted hosts list."""
        self.allowed_hosts.add(host)


# Default validator instance
default_trusted_host_validator = TrustedHostValidator()


# ─── Security Headers ───────────────────────────────────────────────────

SECURITY_HEADERS: Dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Referrer-Policy": security_settings.referrer_policy,
}


def get_security_headers(include_hsts: bool = True) -> Dict[str, str]:
    """Get security response headers.

    Args:
        include_hsts: Whether to include Strict-Transport-Security header.

    Returns:
        Dictionary of security headers.
    """
    headers = dict(SECURITY_HEADERS)

    if include_hsts and security_settings.enable_security_headers:
        hsts_value = f"max-age={security_settings.hsts_max_age}"
        if security_settings.hsts_include_subdomains:
            hsts_value += "; includeSubDomains"
        headers["Strict-Transport-Security"] = hsts_value

    if security_settings.content_security_policy:
        headers["Content-Security-Policy"] = security_settings.content_security_policy

    return headers


def validate_content_type(
    content_type: str, allowed_types: Optional[List[str]] = None
) -> str:
    """Validate that a content type is allowed."""
    if not content_type:
        return content_type

    # Extract media type (ignore parameters like charset)
    media_type = content_type.split(";")[0].strip().lower()

    default_allowed = [
        "application/json",
        "application/x-www-form-urlencoded",
        "multipart/form-data",
        "text/plain",
        "text/html",
    ]
    allowed = allowed_types or default_allowed
    allowed_lower = [t.lower() for t in allowed]

    if media_type not in allowed_lower:
        raise SecurityPolicyViolation(
            message=f"Content type '{media_type}' is not allowed",
            policy="content_type",
            details={"content_type": media_type, "allowed_types": allowed},
        )

    return content_type


def validate_origin(
    origin: Optional[str], allowed_origins: Optional[List[str]] = None
) -> Optional[str]:
    """Validate an Origin header value."""
    if not origin:
        return origin

    allowed = allowed_origins or security_settings.cors_origins if hasattr(
        security_settings, 'cors_origins'
    ) else []

    if origin not in allowed:
        raise SecurityPolicyViolation(
            message=f"Origin '{origin}' is not allowed",
            policy="origin",
            details={"origin": origin, "allowed_origins": allowed},
        )

    return origin


def get_request_metadata(
    headers: Dict[str, str],
    client_host: Optional[str] = None,
) -> Dict[str, Any]:
    """Extract safe request metadata for logging/audit.

    Does not include sensitive information like authorization headers.
    """
    sensitive_headers = {
        "authorization", "cookie", "x-api-key", "x-auth-token",
        "proxy-authorization",
    }

    metadata: Dict[str, Any] = {
        "client_host": client_host,
    }

    for key, value in headers.items():
        key_lower = key.lower()
        if key_lower not in sensitive_headers:
            metadata[key_lower] = value

    return metadata