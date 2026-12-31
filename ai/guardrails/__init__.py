"""StaticFlowAI AI Guardrail Definitions"""

from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field, validator


# ─── Guardrail Types ─────────────────────────────────────────────────────

class GuardrailType:
    """AI guardrail type constants."""
    PROMPT_INJECTION = "prompt_injection"
    OUTPUT_VALIDATION = "output_validation"
    CONTENT_FILTERING = "content_filtering"
    RATE_LIMITING = "rate_limiting"
    TOPIC_RESTRICTION = "topic_restriction"
    PII_DETECTION = "pii_detection"


# ─── Guardrail Rule ──────────────────────────────────────────────────────

class GuardrailRule(BaseModel):
    """Guardrail rule definition."""
    id: str = Field(..., description="Rule identifier")
    name: str = Field(..., description="Rule name")
    type: str = Field(..., description="Guardrail type")
    enabled: bool = Field(default=True, description="Whether rule is enabled")
    config: Dict[str, Any] = Field(
        default_factory=dict, description="Rule-specific configuration"
    )
    severity: Literal["low", "medium", "high", "critical"] = Field(
        default="medium", description="Rule severity level"
    )


# ─── Guardrail Result ────────────────────────────────────────────────────

class GuardrailResult(BaseModel):
    """Guardrail evaluation result."""
    passed: bool = Field(..., description="Whether guardrail passed")
    rule_id: str = Field(..., description="Rule that was evaluated")
    violations: List[str] = Field(
        default_factory=list, description="Detected violations"
    )
    score: Optional[float] = Field(
        default=None, ge=0.0, le=1.0, description="Confidence score"
    )
    action: Literal["allow", "block", "sanitize", "warn"] = Field(
        default="allow", description="Action to take"
    )
    message: Optional[str] = Field(
        default=None, description="Human-readable result message"
    )


# ─── Guardrail Configuration ─────────────────────────────────────────────

class GuardrailConfig(BaseModel):
    """Guardrail configuration for AI services."""
    enabled: bool = Field(default=True, description="Whether guardrails are enabled")
    rules: List[GuardrailRule] = Field(
        default_factory=list, description="Guardrail rules"
    )
    default_action: Literal["allow", "block", "sanitize", "warn"] = Field(
        default="allow", description="Default action when no rule matches"
    )
    strict_mode: bool = Field(default=False, description="Whether strict mode is enabled")


# ─── Default Guardrail Rules ─────────────────────────────────────────────

DEFAULT_GUARDRAIL_RULES: List[GuardrailRule] = [
    GuardrailRule(
        id="prompt_injection_check",
        name="Prompt Injection Detection",
        type=GuardrailType.PROMPT_INJECTION,
        enabled=True,
        config={"patterns": [], "sensitivity": "high"},
        severity="critical",
    ),
    GuardrailRule(
        id="pii_detection",
        name="PII Detection",
        type=GuardrailType.PII_DETECTION,
        enabled=True,
        config={"entities": ["email", "phone", "ssn", "credit_card"]},
        severity="high",
    ),
    GuardrailRule(
        id="output_validation",
        name="Output Validation",
        type=GuardrailType.OUTPUT_VALIDATION,
        enabled=True,
        config={"max_length": 10000, "blocked_patterns": []},
        severity="medium",
    ),
]


# ─── Export all types ──────────────────────────────────────────────────

__all__ = [
    "GuardrailType",
    "GuardrailRule",
    "GuardrailResult",
    "GuardrailConfig",
    "DEFAULT_GUARDRAIL_RULES",
]