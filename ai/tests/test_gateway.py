"""StaticFlowAI AI Gateway Tests - Gateway Module"""

import pytest
from ai.gateway.gateway import AIRequest, AIResponse, AIUsage
from ai.gateway import DEFAULT_AI_PROVIDER, DEFAULT_AI_MODEL


def test_gateway_import():
    """Test that the gateway module can be imported."""
    from ai.gateway import AIRequest, AIResponse
    assert AIRequest is not None
    AIResponse is not None


def test_gateway_defaults():
    """Test gateway defaults."""
    from ai.gateway import DEFAULT_AI_PROVIDER, DEFAULT_AI_MODEL
    assert DEFAULT_AI_PROVIDER == "nemotron"
    assert DEFAULT_AI_MODEL == "Nemotron"


def test_ai_request_creation():
    """Test AI request creation."""
    from ai.gateway import AIRequest
    request = AIRequest(model="test-model", provider="test-provider")
    assert request.model == "test-model"
    assert request.provider == "test-provider"


def test_ai_response_creation():
    """Test AI response creation."""
    from ai.gateway import AIResponse
    response = AIResponse(model="test-model", provider="test-provider")
    assert response.model == "test-model"
    assert response.provider == "test-provider"


def test_ai_usage_creation():
    """Test AI usage creation."""
    from ai.gateway import AIUsage
    usage = AIUsage(model="test-model", provider="test-provider")
    assert usage.model == "test-model"
    assert usage.provider == "test-provider"
