"""StaticFlowAI AI Gateway - Provider Registry"""

from typing import Dict, Optional, List

from ai.gateway.gateway import AIRequest, AIResponse, AIUsage, STATUS_SUCCESS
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

# Provider registry
_provider_registry: Dict[str, dict] = {}

# Model configuration
_model_configurations: Dict[str, dict] = {}


def register_provider(
    provider_id: str,
    model_id: str,
    display_name: str = None,
    **kwargs,
) -> None:
    """Register a AI provider.

    Args:
        provider_id: Provider identifier (e.g., 'nemotron', 'openai')
        model_id: Model identifier
        display_name: Human-readable display name
    """
    if provider_id in _provider_registry:
        raise AIConfigurationError(
            message=f"Provider {provider_id} already registered",
        )

    _provider_registry[provider_id] = {
        "model_id": model_id,
        "display_name": display_name or provider_id,
        "status": "configured",
        "capabilities": [],
    }

    # Default model configuration
    _model_configurations[provider_id] = {
        "model_id": model_id,
        "temperature": 0.0,
        "max_tokens": 4096,
        "timeout": 30,
        "max_retries": 3,
    }


def get_provider(provider_id: str) -> dict:
    """Get a provider by identifier."""
    if provider_id not in _provider_registry:
        raise AIProviderNotFoundError(
            message=f"Provider {provider_id} not found or not configured",
        )
    return _provider_registry[provider_id]


def get_all_providers() -> Dict[str, dict]:
    """Get all registered providers."""
    return dict(_provider_registry)


def get_model_config(model_id: str) -> dict:
    """Get model configuration."""
    if model_id not in _model_configurations:
        raise AIModelNotFoundError(
            message=f"Model {model_id} not found or not configured",
        )
    return _model_configurations.get(model_id, {})


def list_providers() -> list:
    """List all registered providers."""
    return list(_provider_registry.keys())


def is_provider_available(provider_id: str) -> bool:
    """Check if a provider is available."""
    return provider_id in _provider_registry and _provider_registry[provider_id].get("status") == "configured"


def list_model_configurations() -> dict:
    """List all model configurations."""
    return dict(_model_configurations)


def list_models() -> list:
    """List all registered model identifiers."""
    return list(_model_configurations.keys())


# Example provider configurations (to be overridden by actual provider configs)
def initialize_default_providers():
    """Initialize default provider configurations."""
    register_provider(
        provider_id=PROVIDER_NEMOTRON,
        model_id=DEFAULT_AI_MODEL,
        display_name="NVIDIA Nemotron",
    )
    register_provider(
        provider_id=PROVIDER_OPENAI,
        model_id="gpt-4o",
        display_name="OpenAI GPT-4o",
    )
    register_provider(
        provider_id=PROVIDER_ANTHROPIC,
        model_id="claude-3-opus-20240229",
        display_name="Anthropic Claude 3 Opus",
    )


# Initialize default providers on import
try:
    initialize_default_providers()
except Exception:
    # If there's an issue with default provider registration,
    # it will be handled at runtime
    pass
PYEOF