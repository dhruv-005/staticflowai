"""StaticFlowAI AI Context Management"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


# ─── Context Types ───────────────────────────────────────────────────────

class ContextType:
    """AI context type constants."""
    USER_CONTEXT = "user_context"
    ORGANIZATION_CONTEXT = "organization_context"
    PROJECT_CONTEXT = "project_context"
    SESSION_CONTEXT = "session_context"
    REQUEST_CONTEXT = "request_context"


# ─── Context Entry ───────────────────────────────────────────────────────

class ContextEntry(BaseModel):
    """AI context entry definition."""
    key: str = Field(..., description="Context key")
    value: Any = Field(..., description="Context value")
    context_type: str = Field(..., description="Context type")
    ttl: Optional[int] = Field(
        default=None, description="Time to live in seconds"
    )
    created_at: Optional[str] = Field(
        default=None, description="Creation timestamp ISO 8601"
    )
    expires_at: Optional[str] = Field(
        default=None, description="Expiration timestamp ISO 8601"
    )


# ─── Context Manager ─────────────────────────────────────────────────────

class AIContext(BaseModel):
    """AI context container."""
    context_id: str = Field(..., description="Context identifier")
    entries: Dict[str, Any] = Field(
        default_factory=dict, description="Context entries"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Context metadata"
    )
    created_at: Optional[str] = Field(
        default=None, description="Creation timestamp ISO 8601"
    )
    updated_at: Optional[str] = Field(
        default=None, description="Last update timestamp ISO 8601"
    )

    def get(self, key: str, default: Any = None) -> Any:
        """Get a context value by key."""
        return self.entries.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a context value."""
        self.entries[key] = value

    def remove(self, key: str) -> bool:
        """Remove a context value by key."""
        if key in self.entries:
            del self.entries[key]
            return True
        return False


# ─── Export all types ──────────────────────────────────────────────────

__all__ = [
    "ContextType",
    "ContextEntry",
    "AIContext",
]