"""StaticFlowAI AI Gateway - Request and Response Validation"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator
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


# ─── AI Request Validation ───────────────────────────────────────────

def validate_ai_request(request: AIRequest) -> bool:
    """Validate an AI request.

    Args:
        request: The AI request to validate.

    Returns:
        bool: True if the request is valid, False otherwise.
    """
    if not request.model:
        raise AIRequestValidationError(
            message="Model is required",
        )
    if not request.provider:
        request.provider = "nemotron"
    return True


def validate_ai_response(response: dict) -> bool:
    """Validate an AI response.

    Args:
        response: The AI response to validate.

    Returns:
        bool: True if the response is valid, False otherwise.
    """
    if not response:
        return False
    if not isinstance(response, dict):
        return False
    if "model" not in response:
        return False
    if "choices" not in response:
        return False
    return True


# ─── AI Response Validation ──────────────────────────────────────────

def validate_ai_response_structure(response: dict) -> dict:
    """Validate and normalize an AI response.

    Args:
        response: The AI response to validate.

    Returns:
        dict: The validated and normalized response.
    """
    if not isinstance(response, dict):
        return {"role": "assistant", "content": str(response)}

    # Validate required fields
    if "model" not in response:
        response["model"] = "Nemotron"
    if "choices" not in response:
        response["choices"] = [{"role": "assistant", "content": ""}]

    # Validate choices
    if "choices" in response:
        for choice in response["choices"]:
            if "role" not in choice:
                choice["role"] = "assistant"
            if "content" not in choice:
                choice["content"] = ""

    return response


# ─── AI Usage Validation ───────────────────────────────────────────

def validate_ai_usage(usage: AIUsage) -> bool:
    """Validate AI usage information.

    Args:
        usage: The AI usage information.

    Returns:
        bool: True if the usage is valid, False otherwise.
    """
    if not isinstance(usage, AIUsage):
        return False
    if usage.prompt_tokens is not None and usage.prompt_tokens < 0:
        return False
    if usage.completion_tokens is not None and usage.completion_tokens < 0:
        return False
    if usage.total_tokens is not None and usage.total_tokens < 0:
        return False
    if usage.prompt_tokens is not None and usage.completion_tokens is not None:
        if usage.total_tokens is not None:
            if usage.total_tokens != usage.prompt_tokens + usage.completion_tokens:
                return False
    return True


# ─── AI Usage Validation ─────────────────────────────────────────────

def extract_usage_from_response(response: dict) -> AIUsage:
    """Extract usage information from an AI response.

    Args:
        response: The AI response.

    Returns:
        AIUsage: The extracted usage information.
    """
    if not isinstance(response, dict):
        return AIUsage()

    return AIUsage(
        model=response.get("model", "Nemotron"),
        provider=response.get("provider", "nemotron"),
        prompt_tokens=resp.get("prompt_tokens"),
        completion_tokens=resp.get("completion_tokens"),
        total_tokens=resp.get("total_tokens"),
    )


# ─── AI Usage Tracking ─────────────────────────────────────────────

class AIUsageTracker:
    """AI usage tracker."""

    def __init__(self):
        self._usage_records: List[dict] = []

    def record(self, usage: AIUsage) -> None:
        """Record AI usage.

        Args:
            usage: The AI usage information.
        """
        self._usage_records.append(
            {
                "model": usage.model,
                "provider": usage.provider,
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "total_tokens": usage.total_tokens,
                "timestamp": __import__("time").time(),
            }

        )

    def get_records(self) -> list:
        """Get all usage records."""
        return self._usage_records

    def get_total_tokens(self) -> int:
        """Get total tokens usage."""
        return sum(
            r["prompt_tokens"] + r["completion_tokens"]
            for r in self._usage_records
        )

    def clear(self) -> None:
        """Clear all usage records."""
        self._usage_records = []


# ─── AI Usage Tracking ─────────────────────────────────────────────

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
