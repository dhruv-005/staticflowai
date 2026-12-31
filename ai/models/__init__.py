"""StaticFlowAI AI Model Definitions"""

from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field, validator


# ─── AI Model Types ─────────────────────────────────────────────────────

class AIModelType(BaseModel):
    """AI model type definition."""
    id: str = Field(..., description="Model identifier")
    name: str = Field(..., description="Human-readable model name")
    provider: str = Field(..., description="Provider identifier")
    context_window: int = Field(default=4096, description="Model context window size")
    max_tokens: int = Field(default=4096, description="Maximum generation tokens")
    capabilities: List[str] = Field(
        default_factory=list, description="Model capabilities"
    )
    is_active: bool = Field(default=True, description="Whether model is active")
    cost_per_token: Optional[float] = Field(
        default=None, description="Cost per token"
    )


# ─── AI Model Configuration ─────────────────────────────────────────────

class AIModelConfig(BaseModel):
    """AI model configuration for provider adapters."""
    model_id: str = Field(..., description="Model identifier")
    provider_id: str = Field(..., description="Provider identifier")
    temperature: float = Field(default=0.0, ge=0.0, le=1.0, description="Sampling temperature")
    max_tokens: int = Field(default=4096, ge=1, description="Maximum tokens")
    timeout: int = Field(default=30, ge=1, description="Request timeout in seconds")
    max_retries: int = Field(default=3, ge=0, description="Maximum retry attempts")
    extra_params: Optional[Dict[str, Any]] = Field(
        default=None, description="Extra provider-specific parameters"
    )


# ─── AI Model Registry Entry ────────────────────────────────────────────

class ModelRegistryEntry(BaseModel):
    """Model registry entry for tracking available models."""
    provider: str = Field(..., description="Provider identifier")
    model_id: str = Field(..., description="Model identifier")
    display_name: str = Field(..., description="Display name")
    model_type: str = Field(default="text", description="Model type: text, embedding, multimodal")
    is_default: bool = Field(default=False, description="Whether this is the default model")
    is_available: bool = Field(default=True, description="Whether model is available")


# ─── AI Model Capabilities ──────────────────────────────────────────────

class ModelCapability:
    """AI model capability constants."""
    TEXT_GENERATION = "text_generation"
    CODE_GENERATION = "code_generation"
    EMBEDDING = "embedding"
    MULTIMODAL = "multimodal"
    FUNCTION_CALLING = "function_calling"
    STREAMING = "streaming"


# ─── Export all types ──────────────────────────────────────────────────

__all__ = [
    "AIModelType",
    "AIModelConfig",
    "ModelRegistryEntry",
    "ModelCapability",
]