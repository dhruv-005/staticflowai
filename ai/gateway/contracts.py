"""StaticFlowAI AI Gateway - AI Request and Response Contracts"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any, Union
from pydantic import Field


# ─── AI Request ──────────────────────────────────────────────────────

class AIRequest(BaseModel):
    """AI request contract."""

    model_config = {"protected_namespaces": ()}

    model: str = Field(
        default="Nemotron",
        description="AI model identifier",
        title="Model",
    )
    provider: str = Field(
        default="nemotron",
        description="AI provider identifier",
        title="Provider",
    )
    system: Optional[str] = Field(
        default=None,
        description="System instruction/prompt",
        title="System Instruction",
    )
    messages: Optional[List[str]] = Field(
        default=None,
        description="Conversation messages",
        title="Messages",
    )
    temperature: Optional[float] = Field(
        default=0.0,
        description="Sampling temperature",
        ge=0.0,
        le=1.0,
        title="Temperature",
    )
    max_tokens: Optional[int] = Field(
        default=4096,
        description="Maximum tokens to generate",
        ge=1,
        title="Max Tokens",
    )
    stream: Optional[bool] = Field(
        default=False,
        description="Whether to stream response",
        title="Stream",
    )
    timeout: Optional[float] = Field(
        default=30.0,
        description="Timeout in seconds",
        ge=0.0,
        title="Timeout",
    )
    stream: Optional[bool] = Field(
        default=False,
        description="Whether to stream response",
        title="Stream",
    )
    timeout: Optional[float] = Field(
        default=30.0,
        description="Timeout in seconds",
        ge=0.0,
        title="Timeout",
    )
    extra: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Extra parameters",
        title="Extra",
    )
    request_id: Optional[str] = Field(
        default=None,
        description="Correlation identifier",
        title="Request ID",
    )
    timestamp: Optional[float] = Field(
        default=None,
        description="Request timestamp",
        title="Timestamp",
    )

    @validator("temperature")
    def validate_temperature(cls, v):
        """Validate temperature."""
        if v is not None and (v < 0.0 or v > 1.0):
            raise ValueError("Temperature must be between 0.0 and 1.0")
        return v

    @validator("max_tokens")
    def validate_max_tokens(cls, v):
        """Validate max tokens."""
        if v is not None and v < 1:
            raise ValueError("Max tokens must be at least 1")
        return v

    @validator("temperature")
    def validate_temperature_cls(v):
        """Validate temperature."""
        if v is not None and (v < 0.0 or v > 1.0):
            raise ValueError("Temperature must be between 0.0 and 1.0")
        return v

    @validator("timeout")
    def validate_timeout(cls, v):
        """Validate timeout."""
        if v is not None and v < 0:
            raise ValueError("Timeout must be non-negative")
        return v


# ─── AI Response ─────────────────────────────────────────────────────

class AIResponse(BaseModel):
    """AI response contract."""

    model_config = {"protected_namespaces": ()}

    model: str = Field(
        default="Nemotron",
        description="AI model identifier",
        title="Model",
    )
    provider: str = Field(
        default="nemotron",
        description="AI provider identifier",
        title="Provider",
    )
    status: str = Field(
        default="success",
        description="Response status",
        title="Status",
    )
    usage: Optional[Any] = Field(
        default=None,
        description="Usage information",
        title="Usage",
    )
    choices: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="Response choices",
        title="Choices",
    )
    usage: Optional[Any] = Field(
        default=None,
        description="Usage information",
        title="Usage",
    )
    error: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Error information",
        title="Error",
    )
    id: Optional[str] = Field(
        default=None,
        description="Response ID",
        title="ID",
    )
    timestamp: Optional[float] = Field(
        default=None,
        description="Response timestamp",
        title="Timestamp",
    )

    @validator("status")
    def validate_status(cls, v):
        """Validate status."""
        if v not in ["success", "error", "timeout", "rate_limit"]:
            raise ValueError(
                f"Invalid status: {v}. Must be one of: success, error, timeout, rate_limit"
            )
        return v

    @validator("choices")
    def validate_choices(cls, v):
        """Validate choices."""
        if v is not None:
            for choice in v:
                if "role" not in choice or "content" not in choice:
                    raise ValueError(
                        "Each choice must have 'role' and 'content' fields"
                    )
        return v


# ─── AI Usage ───────────────────────────────────────────────────────

class AIUsage(BaseModel):
    """AI usage information."""

    model_config = {"protected_namespaces": ()}

    model: str = Field(
        default="Nemotron",
        description="AI model identifier",
        title="Model",
    )
    provider: str = Field(
        default="nemotron",
        description="AI provider identifier",
        title="Provider",
    )
    prompt_tokens: Optional[int] = Field(
        default=None,
        description="Prompt tokens count",
        ge=0,
        title="Prompt Tokens",
    )
    completion_tokens: Optional[int] = Field(
        default=None,
        description="Completion tokens count",
        ge=0,
        title="Completion Tokens",
    )
    total_tokens: Optional[int] = Field(
        default=None,
        description="Total tokens count",
        ge=0,
        title="Total Tokens",
    )
    prompt_token_details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Prompt token details",
        title="Prompt Token Details",
    )
    completion_token_details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Completion token details",
        title="Completion Token Details",
    )
    timestamp: Optional[float] = Field(
        default=None,
        description="Usage timestamp",
        title="Timestamp",
    )

    @validator("total_tokens")
    def validate_total_tokens(cls, v, values):
        """Validate total tokens."""
        if v is not None:
            prompt = values.get("prompt_tokens", 0)
            completion = values.get("completion_tokens", 0)
            if v != prompt + completion:
                raise ValueError(
                    f"Total tokens ({v}) must equal prompt "
                    f"tokens ({prompt}) + completion tokens ({completion})"
                )
        return v


# ─── AI Usage ───────────────────────────────────────────────────────

class AIUsage(BaseModel):
    """AI usage information."""

    model_config = {"protected_namespaces": ()}

    model: str = Field(
        default="Nemotron",
        description="AI model identifier",
        title="Model",
    )
    provider: str = Field(
        default="nemotron",
        description="AI provider identifier",
        title="Provider",
    )
    prompt_tokens: Optional[int] = Field(
        default=None,
        description="Prompt tokens count",
        ge=0,
        title="Prompt Tokens",
    )
    completion_tokens: Optional[int] = Field(
        default=None,
        description="Completion tokens count",
        ge=0,
        title="Completion Tokens",
    )
    total_tokens: Optional[int] = Field(
        default=None,
        description="Total tokens count",
        ge=0,
        title="Total Tokens",
    )
    prompt_token_details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Prompt token details",
        title="Prompt Token Details",
    )
    completion_token_details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Completion token details",
        title="Completion Token Details",
    )
    timestamp: Optional[float] = Field(
        default=None,
        description="Usage timestamp",
        title="Timestamp",
    )


# ─── AI Error ───────────────────────────────────────────────────────

class AIError(BaseModel):
    """AI error information."""

    model_config = {"protected_namespaces": ()}

    code: str = Field(
        default="AI_ERROR",
        description="Error code",
        title="Code",
    )
    message: str = Field(
        default="An error occurred",
        description="Error message",
        title="Message",
    )
    type: str = Field(
        default="AIError",
        description="Error type",
        title="Type",
    )
    timestamp: Optional[float] = Field(
        default=None,
        description="Error timestamp",
        title="Timestamp",
    )

    @validator("timestamp")
    def validate_timestamp(cls, v):
        """Validate timestamp."""
        if v is not None:
            import time
            if v < time.time() - 86400:
                raise ValueError("Timestamp should be recent")
        return v


# ─── AI Usage ───────────────────────────────────────────────────────

class AIUsage(BaseModel):
    """AI usage information."""

    model_config = {"protected_namespaces": ()}

    model: str = Field(
        default="Nemotron",
        description="AI model identifier",
        title="Model",
    )
    provider: str = Field(
        default="nemotron",
        description="AI provider identifier",
        title="Provider",
    )
    prompt_tokens: Optional[int] = Field(
        default=None,
        description="Prompt tokens count",
        ge=0,
        title="Prompt Tokens",
    )
    completion_tokens: Optional[int] = Field(
        default=None,
        description="Completion tokens count",
        ge=0,
        title="Completion Tokens",
    )
    total_tokens: Optional[int] = Field(
        default=None,
        description="Total tokens count",
        ge=0,
        title="Total Tokens",
    )
    prompt_token_details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Prompt token details",
        title="Prompt Token Details",
    )
    completion_token_details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Completion token details",
        title="Completion Token Details",
    )
    timestamp: Optional[float] = Field(
        default=None,
        description="Usage timestamp",
        title="Timestamp",
    )
