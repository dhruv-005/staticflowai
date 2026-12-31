"""StaticFlowAI Security Configuration"""

import os
from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class SecuritySettings(BaseSettings):
    """Security configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="STATICFLOW_SEC_",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── Security Policies ──────────────────────────────────────────────

    enforce_https: bool = Field(
        default=False, description="Require HTTPS for all requests"
    )
    allowed_hosts: List[str] = Field(
        default=["localhost", "127.0.0.1"],
        description="Trusted host values for request validation",
    )
    max_request_size: int = Field(
        default=10485760, description="Maximum request body size in bytes (10MB)"
    )
    max_request_header_size: int = Field(
        default=8192, description="Maximum request header size in bytes"
    )

    # ─── Header Policies ────────────────────────────────────────────────

    enable_security_headers: bool = Field(
        default=True, description="Enable security response headers"
    )
    hsts_max_age: int = Field(
        default=31536000, description="HSTS max-age in seconds (1 year)"
    )
    hsts_include_subdomains: bool = Field(
        default=True, description="Include subdomains in HSTS policy"
    )
    content_security_policy: Optional[str] = Field(
        default=None, description="Content Security Policy header value"
    )
    referrer_policy: str = Field(
        default="strict-origin-when-cross-origin",
        description="Referrer-Policy header value",
    )

    # ─── Input Validation Limits ────────────────────────────────────────

    max_input_length: int = Field(
        default=65536, description="Maximum input string length in characters"
    )
    max_filename_length: int = Field(
        default=255, description="Maximum filename length in characters"
    )
    max_path_depth: int = Field(
        default=16, description="Maximum path depth for path validation"
    )
    allowed_file_extensions: List[str] = Field(
        default=[".json", ".yaml", ".yml", ".toml", ".cfg", ".txt", ".log"],
        description="Allowed file extensions for uploads",
    )

    # ─── Secret Redaction ───────────────────────────────────────────────

    enable_secret_redaction: bool = Field(
        default=True, description="Enable automatic secret redaction in logs"
    )
    redact_patterns: List[str] = Field(
        default=[
            r"sk-[A-Za-z0-9]{20,}",
            r"pk-[A-Za-z0-9]{20,}",
            r"ghp_[A-Za-z0-9]{36,}",
            r"gho_[A-Za-z0-9]{36,}",
            r"eyJ[A-Za-z0-9_-]*\.[A-Za-z0-9_-]*\.[A-Za-z0-9_-]*",
        ],
        description="Regex patterns for secret detection in text",
    )
    redaction_placeholder: str = Field(
        default="[REDACTED]", description="Placeholder for redacted secrets"
    )

    # ─── Rate Limit Defaults ────────────────────────────────────────────

    default_rate_limit: int = Field(
        default=1000, description="Default requests per minute rate limit"
    )
    default_rate_window: int = Field(
        default=60, description="Default rate limit window in seconds"
    )
    burst_allowance: int = Field(
        default=10, description="Burst allowance above base rate limit"
    )
    rate_limit_enabled: bool = Field(
        default=True, description="Enable rate limiting infrastructure"
    )

    # ─── Secure Cookie Configuration ────────────────────────────────────

    cookie_secure: bool = Field(
        default=False, description="Set Secure flag on cookies (True in production)"
    )
    cookie_httponly: bool = Field(
        default=True, description="Set HttpOnly flag on cookies"
    )
    cookie_samesite: str = Field(
        default="lax", description="SameSite cookie attribute (lax, strict, none)"
    )
    cookie_max_age: int = Field(
        default=3600, description="Cookie max age in seconds"
    )

    # ─── Security Logging ───────────────────────────────────────────────

    log_security_events: bool = Field(
        default=True, description="Enable security event logging"
    )
    log_failed_auth: bool = Field(
        default=True, description="Log failed authentication attempts"
    )
    log_rate_limit_violations: bool = Field(
        default=True, description="Log rate limit violations"
    )

    @field_validator("allowed_hosts")
    @classmethod
    def validate_allowed_hosts(cls, v: List[str]) -> List[str]:
        """Validate allowed hosts are not empty strings."""
        if not v:
            raise ValueError("At least one allowed host is required")
        return [h.strip() for h in v if h.strip()]

    @field_validator("cookie_samesite")
    @classmethod
    def validate_samesite(cls, v: str) -> str:
        """Validate SameSite value."""
        if v not in ("lax", "strict", "none"):
            raise ValueError("SameSite must be 'lax', 'strict', or 'none'")
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return os.environ.get("STATICFLOW_ENVIRONMENT", "development") == "production"

    @property
    def cookie_secure_effective(self) -> bool:
        """Get effective cookie_secure value (forced True in production)."""
        return self.cookie_secure or self.is_production


# Default settings instance
security_settings = SecuritySettings()


def get_security_settings() -> SecuritySettings:
    """Get the security settings instance."""
    return security_settings