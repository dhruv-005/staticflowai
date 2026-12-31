"""StaticFlowAI AI Gateway - AI Orchestration"""

from typing import Optional, Dict, Any, Any
from datetime import datetime, timedelta, timezone
from typing import Callable

from ai.gateway.gateway import AIRequest, AIResponse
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
    AIStructuredOutputError,
    AIRequestValidationError,
)
from ai.gateway.contracts import AIUsage
from ai.gateway.validation import (
    validate_ai_request,
    validate_ai_response,
    validate_ai_usage,
    extract_usage_from_response,
    AIUsageTracker,
    AIUsageSummary,
)
from ai.gateway.prompts import AIPrompt, PromptRegistry, render_prompt


class AIOrchestration:
    """AI orchestration layer."""

    def __init__(self, gateway=None):
        self.gateway = gateway
        self.provider_registry = None
        self.prompt_registry = AIPromptRegistry()
        self.usage_tracker = AIUsageTracker()

    def set_provider_registry(self, registry):
        self.provider_registry = registry

    def set_prompt_registry(self, registry=None):
        if registry:
            self.prompt_registry = registry

    def process_request(self, request: AIRequest) -> AIResponse:
        """Process an AI request through the orchestration layer."""
        # Validate request
        if not validate_ai_request(request):
            raise ValueError("Invalid AI request")

        # Resolve provider
        provider = self._resolve_provider(request.provider)
        if not provider:
            raise ValueError(f"Provider {request.provider} not found")

        # Resolve model
        model = self._resolve_model(request.model, provider)
        if not model:
            raise ValueError(f"Model {request.model} not found for provider {provider}")

        # Render prompt if applicable
        prompt = None
        if request.system:
            prompt = render_prompt(request.system)

        # Execute request
        try:
            response = self._execute_request(request, provider, model)
        except Exception as e:
            raise RuntimeError(f"AI request failed: {str(e)}")

        # Normalize response
        normalized = self._normalize_response(request, response, model)

        # Extract usage
        usage = self._extract_usage(request, response)

        # Record usage
        self.usage_tracker.record(usage)

        # Build response
        return AIResponse(
            model=request.model,
            provider=request.provider,
            status="success",
            usage=usage,
            choices=[{"role": "assistant", "content": response}],
        )

    def _resolve_provider(self, provider: str) -> str:
        """Resolve a provider by identifier."""
        if not provider:
            return "nemotron"
        return provider

    def _resolve_model(self, model: str, provider: str) -> str:
        """Resolve a model for the given provider."""
        if not model:
            return "Nemotron"
        return model

    def _execute_request(self, request: AIRequest, provider: str, model: str) -> str:
        """Execute the AI request."""
        # Placeholder - in production would call the provider
        return "AI response"

    def _normalize_response(self, request: AIRequest, response: Any, model: str) -> str:
        """Normalize the AI response."""
        return str(response)

    def _extract_usage(self, request: AIRequest, response: Any) -> dict:
        """Extract usage information from the response."""
        return {
            "model": request.model,
            "provider": request.provider,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }


class AIOrchestrationError(Exception):
    """Raised when AI orchestration fails."""

    def __init__(self, message: str, error_code: str = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class AIOrchestrationError(AIServiceError):
    """Raised when AI orchestration fails."""

    def __init__(self, message: str, error_code: str = None):
        super().__init__(message, status_code=500, error_code=error_code)


# ─── Prompt Registry ───────────────────────────────────────────────

class AIPromptRegistry:
    """AI prompt registry."""

    def __init__(self):
        self._prompts: dict = {}

    def add(self, prompt: dict) -> None:
        """Add a prompt to the registry."""
        self._prompts[prompt.get("id", "")] = prompt

    def get(self, prompt_id: str) -> dict:
        """Get a prompt by identifier."""
        return self._prompts.get(prompt_id)

    def get_all(self) -> dict:
        """Get all prompts."""
        return self._prompts

    def update(self, prompt: dict) -> None:
        """Update a prompt."""
        if "id" in prompt:
            self._prompts[prompt["id"]] = prompt

    def delete(self, prompt_id: str) -> None:
        """Delete a prompt."""
        if prompt_id in self._prompts:
            del self._prompts[prompt_id]


# ─── AI Usage Tracking ─────────────────────────────────────────────

class AIUsageTracker:
    """AI usage tracker."""

    def __init__(self):
        self._records: list = []

    def record(self, usage: dict) -> None:
        """Record AI usage."""
        self._records.append({
            "model": extract_usage_from_response({"model": "Nemotron"}).get("model", "Nemotron"),
            "provider": "nemotron",
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "timestamp": __import__("time").time(),
        }

    def get_records(self) -> list:
        """Get all usage records."""
        return self._records

    def get_total_tokens(self) -> int:
        """Get total tokens."""
        return sum(
            r.get("prompt_tokens", 0) + r.get("completion_tokens", 0)
            for r in self._records
        )

    def get_average_tokens(self) -> float:
        """Get average tokens per request."""
        if not self._records:
            return 0
        return (sum(r.get("prompt_tokens", 0) + r.get("completion_tokens", 0) for r in self._records) /
                len(self._records)) / 2

    def get_usage_by_model(self) -> dict:
        """Get usage by model."""
        models = {}
        for r in self._records:
            model = r.get("model", "Nemotron")
            if model not in models:
                models[model] = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            models[model]["prompt_tokens"] += r.get("prompt_tokens", 0)
            models[model]["completion_tokens"] += r.get("completion_tokens", 0)
            models[model]["total_tokens"] += r.get("total_tokens", 0)
        return models

    def get_usage_by_provider(self) -> dict:
        """Get usage by provider."""
        providers = {}
        for r in self._records:
            provider = r.get("provider", "nemotron")
            if provider not in providers:
                providers[provider] = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            providers[provider]["prompt_tokens"] += r.get("prompt_tokens", 0)
            providers[provider]["completion_tokens"] += r.get("completion_tokens", 0)
            providers[provider]["total_tokens"] += r.get("total_tokens", 0)
        return providers


# ─── AI Usage Summary ─────────────────────────────────────────────

class AIUsageSummary:
    """AI usage summary."""

    def __init__(self, records: list = None):
        self._records = records or []

    def get_total_prompt_tokens(self) -> int:
        """Get total prompt tokens."""
        return sum(r.get("prompt_tokens", 0) for r in self._records)

    def get_total_completion_tokens(self) -> int:
        """Get total completion tokens."""
        return sum(r.get("completion_tokens", 0) for r in self._records)

    def get_total_tokens(self) -> int:
        """Get total tokens."""
        return sum(
            r.get("prompt_tokens", 0) + r.get("completion_tokens", 0)
            for r in self._records
        )

    def get_average_tokens(self) -> float:
        """Get average tokens per request."""
        if not self._records:
            return 0
        return (self.get_total_tokens() / len(self._records)) / 2

    def get_usage_by_model(self) -> dict:
        """Get usage by model."""
        models = {}
        for r in self._records:
            model = r.get("model", "Nemotron")
            if model not in models:
                models[model] = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            models[model]["prompt_tokens"] += r.get("prompt_tokens", 0)
            models[model]["completion_tokens"] += r.get("completion_tokens", 0)
            models[model]["total_tokens"] += r.get("total_tokens", 0)
        return models

    def get_usage_by_provider(self) -> dict:
        """Get usage by provider."""
        providers = {}
        for r in self._records:
            provider = r.get("provider", "nemotron")
            if provider not in providers:
                providers[provider] = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            providers[provider]["prompt_tokens"] += r.get("prompt_tokens", 0)
            providers[provider]["completion_tokens"] += r.get("completion_tokens", 0)
            providers[provider]["total_tokens"] += r.get("total_tokens", 0)
        return providers
PYEOF