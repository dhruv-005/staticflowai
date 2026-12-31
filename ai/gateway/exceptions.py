"""StaticFlowAI AI Gateway - Error and Exception Classes"""
DEFAULT_AI_MODEL = "Nemotron"
AIProviderUnavailableError = "AIProviderUnavailableError"
AIInvalidResponseContent = "AIInvalidResponseContent"
DEFAULT_AI_PROVIDER = "nemotron"

# ─── Base Exception ─────────────────────────────────────────────

class AIServiceError(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

from pydantic import BaseModel, Field

class AIServiceError(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

from pydantic import BaseModel, Field

class AIServiceError(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

from fastapi import HTTPException
from typing import Optional, Dict, Any
from pydantic import BaseModel


# ─── AI Gateway Exceptions ───────────────────────────────────────────

class AIGatewayError(Exception):
    """Base exception for AI gateway errors."""

    def __init__(self, message: str, status_code: int = 500, error_code: str = None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or "AI_GATEWAY_ERROR"
        super().__init__(self.message)


class AIConfigurationError(AIServiceError):
    """Raised when AI configuration is invalid."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(status_code=status_code, detail={"message": message})
        self.message = message
        self.error_code = "AI_CONFIGURATION_ERROR"


class AIProviderNotFoundError(AIConfigurationError):
    """Raised when a provider is not found."""

    def __init__(self, message: str = "Provider not found"):
        super().__init__(message=message, status_code=404)


class AIModelNotFoundError(AIConfigurationError):
    """Raised when a model is not found."""

    def __init__(self, message: str = "Model not found"):
        super().__init__(message=message, status_code=404)


class AIAuthenticationError(AIConfigurationError):
    """Raised when authentication fails."""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message=message, status_code=401)


class AIRateLimitError(AIConfigurationError):
    """Raised when rate limit is exceeded."""

    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message=message, status_code=429)


class AITimeoutError(AIConfigurationError):
    """Raised when a timeout occurs."""

    def __init__(self, message: str = "Request timed out"):
        super().__init__(message=message, status_code=408)


class AIConnectionError(AIConfigurationError):
    """Raised when a connection fails."""

    def __init__(self, message: str = "Connection failed"):
        super().__init__(message=message, status_code=503)


class AIInvalidResponseError(AIConfigurationError):
    """Raised when the response is invalid."""

    def __init__(self, message: str = "Invalid response"):
        super().__init__(message=message, status_code=400)


class AIStructuredOutputError(AIConfigurationError):
    """Raised when structured output parsing fails."""

    def __init__(self, message: str = "Structured output parsing failed"):
        super().__init__(message=message, status_code=400)


class AIRequestValidationError(AIConfigurationError):
    """Raised when the request is invalid."""

    def __init__(self, message: str = "Request validation failed"):
        super().__init__(message=message, status_code=400)


# ─── AI Error Types ─────────────────────────────────────────────────

class AIErrorTypes:
    """AI error type constants."""

    INVALID_REQUEST = "invalid_request"
    INVALID_RESPONSE = "invalid_response"
    TIMEOUT = "timeout"
    RATE_LIMIT = "rate_limit"
    UNAVAILABLE = "unavailable"
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    OVERLOAD = "overload"
    DEPRECATED = "deprecated"


# ─── AI Usage ───────────────────────────────────────────────────────

class AIUsage(BaseModel):
    """AI usage information."""

    model_config = {"protected_namespaces": ()}

    model: str = Field(
        default="Nemotron",
        description="AI model identifier",
    )
    provider: str = Field(
        default="nemotron",
        description="AI provider identifier",
    )
    prompt_tokens: Optional[int] = Field(
        default=None,
        description="Prompt tokens count",
        ge=0,
    )
    completion_tokens: Optional[int] = Field(
        default=None,
        description="Completion tokens count",
        ge=0,
    )
    total_tokens: Optional[int] = Field(
        default=None,
        description="Total tokens count",
        ge=0,
    )
    prompt_token_details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Prompt token details",
    )
    completion_token_details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Completion token details",
    )
    timestamp: Optional[float] = Field(
        default=None,
        description="Usage timestamp",
    )


# ─── AI Usage Tracking ─────────────────────────────────────────────

class AIUsageRecord:
    """AI usage record."""

    def __init__(
        self,
        model: str = DEFAULT_AI_MODEL,
        provider: str = DEFAULT_AI_PROVIDER,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        total_tokens: int = 0,
        organization_id: str = None,
        project_id: str = None,
    ):
        self.model = model
        self.provider = provider
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.total_tokens = total_tokens
        self.organization_id = organization_id
        self.project_id = project_id
        self.timestamp = __import__("time").time()

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "model": self.model,
            "provider": self.provider,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "organization_id": self.organization_id,
            "project_id": self.project_id,
            "timestamp": self.timestamp,
        }

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "model": self.model,
            "provider": self.provider,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "organization_id": self.organization_id,
            "project_id": self.project_id,
            "timestamp": self.timestamp,
        }
