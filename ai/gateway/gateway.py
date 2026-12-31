"""StaticFlowAI AI Gateway - Core Gateway Implementation"""
STATUS_SUCCESS = "success"

import json
import time
import uuid
from typing import Optional, Dict, Any, List, Any, overload

from pydantic import BaseModel, Field

from ai.gateway import DEFAULT_AI_PROVIDER, DEFAULT_AI_MODEL, DEFAULT_TIMEOUT_SECONDS, DEFAULT_MAX_RETRIES
from ai.gateway import PROVIDER_NEMOTRON, PROVIDER_OPENAI, PROVIDER_ANTHROPIC

from fastapi import HTTPException

from ai.gateway.contracts import AIRequest, AIResponse, AIUsage
from ai.gateway.exceptions import (
    AIConfigurationError,
    AIProviderNotFoundError,
    AIModelNotFoundError,
    AIAuthenticationError,
    AIRateLimitError,
    AITimeoutError,
    AIConnectionError,
    AIProviderUnavailableError,
    AIInvalidResponseError,
    AIInvalidResponseContent,
    AIStructuredOutputError,
    AIRequestValidationError,
)

logger = None  # Will be set by the application logging configuration


class AIServiceError(Exception):
    """Base exception for AI service errors."""

    def __init__(self, message: str, error_code: str = None, status_code: int = 500):
        self.message = message
        self.error_code = error_code or "AI_SERVICE_ERROR"
        self.status_code = status_code
        super().__init__(self.message)


class AIConfigurationError(AIServiceError):
    """Raised when AI configuration is invalid or missing."""


class AIProviderNotFoundError(AIServiceError):
    """Raised when a provider is not registered or available."""


class AIModelNotFoundError(AIServiceError):
    """Raised when a model is not found or not available."""


class AIAuthenticationError(AIServiceError):
    """Raised when authentication with the provider fails."""


class AIRateLimitError(AIServiceError):
    """Raised when the provider rate limit is exceeded."""


class AITimeoutError(AIServiceError):
    """Raised when the request times out."""


class AIConnectionError(AIServiceError):
    """Raised when a connection to the provider fails."""


class AIInvalidResponseError(AIServiceError):
    """Raised when the provider response is invalid or malformed."""


class AIStructuredOutputError(AIServiceError):
    """Raised when structured output parsing fails."""


class AIRequestValidationError(AIServiceError):
    """Raised when the AI request is invalid."""


# ─── AI Request ──────────────────────────────────────────────────────

class AIRequest(BaseModel):
    """AI request contract."""

    model_config = {"protected_namespaces": ()}

    model: str = Field(
        default=DEFAULT_AI_MODEL,
        description="AI model identifier",
    )
    provider: str = Field(
        default=DEFAULT_AI_PROVIDER,
        description="AI provider identifier",
    )
    system: Optional[str] = Field(
        default=None,
        description="System instruction/prompt",
    )
    messages: Optional[List[str]] = Field(
        default=None,
        description="Conversation messages",
    )
    temperature: Optional[float] = Field(
        default=None,
        description="Sampling temperature",
        ge=0.0,
        le=1.0,
    )
    max_tokens: Optional[int] = Field(
        default=None,
        description="Maximum tokens to generate",
        ge=1,
    )
    temperature: Optional[float] = Field(
        default=None,
        description="Sampling temperature",
        ge=0.0,
        le=1.0,
    )
    stream: Optional[bool] = Field(
        default=False,
        description="Whether to stream response",
    )
    timeout: Optional[float] = Field(
        default=None,
        description="Timeout in seconds",
        ge=0.0,
    )
    timeout: Optional[float] = Field(
        default=None,
        description="Timeout in seconds",
        ge=0.0,
    )
    extra: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Extra parameters",
    )
    request_id: Optional[str] = Field(
        default=None,
        description="Correlation identifier",
    )
    timestamp: Optional[float] = Field(
        default=None,
        description="Request timestamp",
    )

    def model_post_init(self, __context: Any) -> None:
        """Initialize request with defaults."""
        if self.timestamp is None:
            self.timestamp = time.time()
        if self.request_id is None:
            self.request_id = str(uuid.uuid4())


# ─── AI Response ─────────────────────────────────────────────────────

class AIResponse(BaseModel):
    """AI response contract."""

    model_config = {"protected_namespaces": ()}

    model: str = Field(
        default=DEFAULT_AI_MODEL,
        description="AI model identifier",
    )
    provider: str = Field(
        default=DEFAULT_AI_PROVIDER,
        description="AI provider identifier",
    )
    status: str = Field(
        default=STATUS_SUCCESS,
        description="Response status",
    )
    usage: Optional[AIUsage] = Field(
        default=None,
        description="Usage information",
    )
    choices: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="Response choices",
    )
    usage: Optional[AIUsage] = Field(
        default=None,
        description="Usage information",
    )
    error: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Error information",
    )
    id: Optional[str] = Field(
        default=None,
        description="Response ID",
    )
    timestamp: Optional[float] = Field(
        default=None,
        description="Response timestamp",
    )

    def model_post_init(self, __context: Any) -> None:
        """Initialize response with defaults."""
        if self.timestamp is None:
            self.timestamp = time.time()


# ─── AI Usage ───────────────────────────────────────────────────────

class AIUsage(BaseModel):
    """AI usage information."""

    model_config = {"protected_namespaces": ()}

    model: str = Field(
        default=DEFAULT_AI_MODEL,
        description="AI model identifier",
    )
    provider: str = Field(
        default=DEFAULT_AI_PROVIDER,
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

    def model_post_init(self, __context: Any) -> None:
        """Initialize usage with defaults."""
        if self.timestamp is None:
            self.timestamp = time.time()


# ─── AI Orchestration ──────────────────────────────────────────────

class AIOrchestrationError(Exception):
    """Raised when AI orchestration fails."""

    def __init__(self, message: str, error_code: str = None, status_code: int = 500):
        self.message = message
        self.error_code = error_code or "AI_ORCHESTRATION_ERROR"
        self.status_code = status_code
        super().__init__(self.message)


class AIOrchestration:
    """AI orchestration layer."""

    def __init__(self, gateway=None):
        self.gateway = gateway
        self.provider_registry = None
        self.prompt_registry = None

    def set_registry(self, registry):
        self.provider_registry = registry

    def set_prompt_registry(self, registry):
        self.prompt_registry = registry

    async def process_request(self, request: AIRequest) -> AIResponse:
        """Process an AI request through the orchestration layer."""
        # Validate request
        if not self._validate_request(request):
            raise AIRequestValidationError(
                message="Invalid AI request",
                status_code=400,
            )

        # Resolve provider
        provider = self._resolve_provider(request.provider)
        if not provider:
            raise AIProviderNotFoundError(
                message=f"Provider {request.provider} not found or unavailable",
                status_code=404,
            )

        # Resolve model
        model = self._resolve_model(request.model, provider)
        if not model:
            raise AIModelNotFoundError(
                message=f"Model {request.model} not found for provider {provider}",
                status_code=404,
            )

        # Execute request
        try:
            response = await self._execute_request(request, provider, model)
        except AITimeoutError:
            raise
        except AIProviderUnavailableError:
            raise
        except AIAuthenticationError:
            raise
        except AIConnectionError:
            raise
        except Exception as e:
            raise AIProviderUnavailableError(
                message=f"Provider error: {str(e)}",
                status_code=500,
            )

        # Normalize response
        response = self._normalize_response(request, response, model)

        # Extract usage
        usage = self._extract_usage(request, response)

        # Build response
        return AIResponse(
            model=request.model,
            provider=request.provider,
            status=STATUS_SUCCESS,
            usage=usage,
            choices=[{"role": "assistant", "content": response}],
            request_id=request.request_id,
            timestamp=time.time(),
        )

    def _validate_request(self, request: AIRequest) -> bool:
        """Validate the AI request."""
        if not request.model:
            return False
        if not request.provider:
            request.provider = DEFAULT_AI_PROVIDER
        return True

    def _resolve_provider(self, provider: str) -> Optional[Any]:
        """Resolve a provider by identifier."""
        if not provider:
            provider = DEFAULT_AI_PROVIDER
        if provider == PROVIDER_NEMOTRON:
            return "nemotron"
        if provider == PROVIDER_OPENAI:
            return "openai"
        if provider == PROVIDER_ANTHROPIC:
            return "anthropic"
        return None

    def _resolve_model(self, model: str, provider: str) -> Optional[str]:
        """Resolve a model for the given provider."""
        if not model:
            model = DEFAULT_AI_MODEL
        if provider == PROVIDER_NEMOTRON and model == DEFAULT_AI_MODEL:
            return "Nemotron"
        return None

    async def _execute_request(self, request: AIRequest, provider: str, model: str) -> Any:
        """Execute the AI request."""
        # This is a placeholder - actual implementation would call the provider
        # For now, return a mock response
        return {
            "content": "Mock AI response",
            "model": request.model,
            "provider": request.provider,
        }

    def _normalize_response(self, request: AIRequest, response: Any, model: str) -> str:
        """Normalize the AI response."""
        if isinstance(response, dict):
            return response.get("content", str(response))
        return str(response)

    def _extract_usage(self, request: AIRequest, response: Any) -> AIUsage:
        """Extract usage information from the response."""
        return AIUsage(
            model=request.model,
            provider=request.provider,
        )
