"""StaticFlowAI Monitoring Configuration"""

import os
from typing import Optional, List, Dict, Any
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class MonitoringSettings(BaseSettings):
    """Monitoring configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="STATICFLOW_MON_",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── General Monitoring ─────────────────────────────────────────────

    enabled: bool = Field(
        default=True, description="Enable monitoring infrastructure"
    )
    environment: str = Field(
        default="development", description="Environment name"
    )
    service_name: str = Field(
        default="staticflowai-api", description="Service identifier"
    )
    service_version: str = Field(
        default="0.1.0", description="Service version"
    )

    # ─── Logging Configuration ──────────────────────────────────────────

    log_structured: bool = Field(
        default=True, description="Enable structured JSON logging"
    )
    log_correlation_ids: bool = Field(
        default=True, description="Include correlation IDs in logs"
    )
    log_request_metadata: bool = Field(
        default=True, description="Include request metadata in logs"
    )
    log_security_events: bool = Field(
        default=True, description="Include security events in logs"
    )
    log_level: str = Field(
        default="INFO", description="Root log level"
    )
    log_level_http: str = Field(
        default="WARNING", description="HTTP request log level"
    )

    # ─── Metrics Configuration ──────────────────────────────────────────

    metrics_enabled: bool = Field(
        default=True, description="Enable metrics collection"
    )
    metrics_retention_hours: int = Field(
        default=168, description="Metrics retention in hours (7 days)"
    )
    metrics_export_endpoint: Optional[str] = Field(
        default=None, description="Prometheus metrics export endpoint URL"
    )
    metrics_sample_rate: float = Field(
        default=1.0, description="Metrics sampling rate (0.0 to 1.0)"
    )

    # ─── Health Check Configuration ────────────────────────────────────

    health_check_interval: int = Field(
        default=30, description="Health check interval in seconds"
    )
    health_timeout: int = Field(
        default=5, description="Health check timeout in seconds"
    )
    readiness_delay: int = Field(
        default=5, description="Readiness delay in seconds after startup"
    )
    health_interval: int = Field(
        default=10, description="Health check interval in seconds"
    )

    # ─── Request Monitoring Configuration ──────────────────────────────

    request_monitoring_enabled: bool = Field(
        default=True, description="Enable request monitoring middleware"
    )
    request_include_headers: bool = Field(
        default=False, description="Include request headers in monitoring"
    )
    request_sanitize_sensitive: bool = Field(
        default=True, description="Sanitize sensitive data in request monitoring"
    )

    # ─── Database Monitoring Configuration ─────────────────────────────

    database_monitoring_enabled: bool = Field(
        default=True, description="Enable database connection monitoring"
    )
    database_slow_query_threshold: float = Field(
        default=1.0, description="Slow query threshold in seconds"
    )
    database_connection_monitoring: bool = Field(
        default=True, description="Enable database connection pool monitoring"
    )

    # ─── Worker Monitoring Configuration ───────────────────────────────

    worker_monitoring_enabled: bool = Field(
        default=True, description="Enable worker job monitoring"
    )
    worker_job_duration_threshold: float = Field(
        default=30.0, description="Slow job duration threshold in seconds"
    )
    worker_failure_tracking: bool = Field(
        default=True, description="Enable worker job failure tracking"
    )

    # ─── AI Provider Monitoring Configuration ──────────────────────────

    ai_provider_monitoring_enabled: bool = Field(
        default=True, description="Enable AI provider request monitoring"
    )
    ai_provider_timeout_threshold: float = Field(
        default=30.0, description="AI provider timeout threshold in seconds"
    )
    ai_provider_failure_tracking: bool = Field(
        default=True, description="Enable AI provider failure tracking"
    )

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v.upper()

    @field_validator("metrics_sample_rate")
    @classmethod
    def validate_sample_rate(cls, v: float) -> float:
        """Validate metrics sample rate."""
        if not 0.0 <= v <= 1.0:
            raise ValueError("Metrics sample rate must be between 0.0 and 1.0")
        return v

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment in ("development", "staging")

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == "production"


# Default settings instance
monitoring_settings = MonitoringSettings()


def get_monitoring_settings() -> MonitoringSettings:
    """Get the monitoring settings instance."""
    return monitoring_settings