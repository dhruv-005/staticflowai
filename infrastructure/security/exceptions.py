"""StaticFlowAI Security Exceptions"""

from typing import Optional, Dict, Any
from fastapi import HTTPException, status


class SecurityError(Exception):
    """Base exception for security-related errors."""

    def __init__(
        self,
        message: str,
        code: str = "SECURITY_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)


class SecurityConfigurationError(SecurityError):
    """Raised when security configuration is invalid."""

    def __init__(
        self,
        message: str = "Security configuration error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="SECURITY_CONFIGURATION_ERROR",
            details=details,
        )


class SecurityPolicyViolation(SecurityError):
    """Raised when a security policy is violated."""

    def __init__(
        self,
        message: str = "Security policy violation",
        policy: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="SECURITY_POLICY_VIOLATION",
            details={**(details or {}), "policy": policy} if policy else details,
        )


class SecretExposureError(SecurityError):
    """Raised when a secret is detected in an unsafe context."""

    def __init__(
        self,
        message: str = "Secret exposure detected",
        context: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="SECRET_EXPOSURE_ERROR",
            details={**(details or {}), "context": context} if context else details,
        )


class InputValidationError(SecurityError):
    """Raised when input fails security validation."""

    def __init__(
        self,
        message: str = "Input validation failed",
        field: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="INPUT_VALIDATION_ERROR",
            details={**(details or {}), "field": field} if field else details,
        )


class PathTraversalError(SecurityError):
    """Raised when a path traversal attempt is detected."""

    def __init__(
        self,
        message: str = "Path traversal attempt detected",
        path: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="PATH_TRAVERSAL_ERROR",
            details={**(details or {}), "path": path} if path else details,
        )


class RateLimitExceeded(SecurityError):
    """Raised when a rate limit is exceeded."""

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        limit: Optional[int] = None,
        window: Optional[int] = None,
        retry_after: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="RATE_LIMIT_EXCEEDED",
            details={
                **(details or {}),
                "limit": limit,
                "window": window,
                "retry_after": retry_after,
            },
        )


class SecurityHTTPException(HTTPException):
    """HTTP exception for security errors with structured detail."""

    def __init__(
        self,
        status_code: int = status.HTTP_403_FORBIDDEN,
        code: str = "SECURITY_ERROR",
        message: str = "Security error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            status_code=status_code,
            detail={
                "error": code,
                "message": message,
                "details": details or {},
            },
        )