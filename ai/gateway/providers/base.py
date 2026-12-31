"""StaticFlowAI AI Gateway - Base Provider Adapter"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List

from ai.gateway.gateway import AIRequest, AIResponse, AIUsage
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


class BaseProvider(ABC):
    """Base class for AI provider adapters."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.provider_id = self.__class__.__name__.lower().replace("provider", "")
        self.model_id = self._get_model_id()
        self.timeout = self._get_timeout()
        self.max_retries = self._get_max_retries()

    @property
    def name(self) -> str:
        """Get the provider name."""
        return self.__class__.__name__

    @property
    def model(self) -> str:
        """Get the model identifier."""
        return self.model_id

    @property
    def capabilities(self) -> List[str]:
        """Get the provider capabilities."""
        return []

    @property
    def timeout(self) -> int:
        """Get the timeout in seconds."""
        return self._timeout

    @property
    def max_retries(self) -> int:
        """Get the maximum number of retries."""
        return self._max_retries

    @abstractmethod
    def _get_model_id(self) -> str:
        """Get the model identifier."""

    @abstractmethod
    def _get_timeout(self) -> int:
        """Get the timeout in seconds."""

    @abstractmethod
    def _get_max_retries(self) -> int:
        """Get the maximum number of retries."""

    @abstractmethod
    async def generate(self, messages: list, **kwargs) -> dict:
        """Generate a response from the provider.

        Args:
            messages: List of conversation messages.
            **kwargs: Additional parameters.

        Returns:
            dict: Generated response.
        """
        raise NotImplementedError("Subclasses must implement this method")

    @abstractmethod
    async def check_health(self) -> dict:
        """Check provider health.

        Returns:
            dict: Health status information.
        """
        raise NotImplementedError("Subclasses must implement this method")

    def _validate_response(self, response: dict) -> bool:
        """Validate the provider response.

        Args:
            response: The provider response.

        Returns:
            bool: True if the response is valid, False otherwise.
        """
        return bool(response and isinstance(response, dict))

    def _normalize_response(self, response: dict) -> dict:
        """Normalize the provider response.

        Args:
            response: The provider response.

        Returns:
            dict: Normalized response.
        """
        return response

    def _handle_error(self, error: Exception) -> None:
        """Handle provider errors.

        Args:
            error: The error to handle.
        """
        raise AIProviderUnavailableError(
            message=f"Provider {self.__class__.__name__} error: {str(e)}",
        )


# Example concrete provider adapter
class NemotronAdapter(BaseProvider):
    """Nemotron provider adapter.

    Handles communication with the NVIDIA Nemotron API.
    """

    def _get_model_id(self) -> str:
        return "Nemotron"

    def _get_timeout(self) -> int:
        return 30

    def _get_max_retries(self) -> int:
        return 3

    async def generate(self, messages: list, **kwargs) -> dict:
        """Generate a response from Nemotron.

        Args:
            messages: List of conversation messages.
            **kwargs: Additional parameters.

        Returns:
            dict: Generated response.
        """
        # Implementation-specific logic
        raise NotImplementedError("Subclasses must implement this method")

    async def check_health(self) -> dict:
        """Check Nemotron provider health.

        Returns:
            dict: Health status information.
        """
        # Implementation-specific logic
        return {"status": "healthy", "model": self.model}
PYEOF