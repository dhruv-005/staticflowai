"""StaticFlowAI AI Agent Definitions"""

from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field, validator


# ─── Agent Types ─────────────────────────────────────────────────────────

class AgentType:
    """AI agent type constants."""
    ORCHESTRATOR = "orchestrator"
    GENERATOR = "generator"
    REVIEWER = "reviewer"
    ANALYZER = "analyzer"
    PLANNER = "planner"


# ─── Agent Capability ────────────────────────────────────────────────────

class AgentCapability(BaseModel):
    """AI agent capability definition."""
    name: str = Field(..., description="Capability name")
    description: Optional[str] = Field(default=None, description="Capability description")
    input_types: List[str] = Field(default_factory=list, description="Supported input types")
    output_types: List[str] = Field(default_factory=list, description="Supported output types")


# ─── Agent Definition ────────────────────────────────────────────────────

class AgentDefinition(BaseModel):
    """AI agent definition."""
    id: str = Field(..., description="Agent identifier")
    name: str = Field(..., description="Agent name")
    type: str = Field(default=AgentType.GENERATOR, description="Agent type")
    description: Optional[str] = Field(default=None, description="Agent description")
    capabilities: List[AgentCapability] = Field(
        default_factory=list, description="Agent capabilities"
    )
    is_active: bool = Field(default=True, description="Whether agent is active")
    config: Dict[str, Any] = Field(
        default_factory=dict, description="Agent-specific configuration"
    )


# ─── Agent Task ──────────────────────────────────────────────────────────

class AgentTask(BaseModel):
    """AI agent task definition."""
    id: str = Field(..., description="Task identifier")
    agent_id: str = Field(..., description="Agent identifier")
    task_type: str = Field(..., description="Task type")
    input_data: Dict[str, Any] = Field(
        default_factory=dict, description="Task input data"
    )
    status: Literal["pending", "running", "completed", "failed", "cancelled"] = Field(
        default="pending", description="Task status"
    )
    output_data: Optional[Dict[str, Any]] = Field(
        default=None, description="Task output data"
    )
    error: Optional[str] = Field(
        default=None, description="Error message if failed"
    )


# ─── Default Agent Definitions ───────────────────────────────────────────

DEFAULT_AGENT_DEFINITIONS: List[AgentDefinition] = [
    AgentDefinition(
        id="requirement_analyzer",
        name="Requirement Analyzer",
        type=AgentType.ANALYZER,
        description="Analyzes natural language requirements for API generation",
        capabilities=[
            AgentCapability(
                name="requirement_parsing",
                description="Parse requirements from natural language",
                input_types=["text"],
                output_types=["structured_requirements"]
            ),
        ],
    ),
    AgentDefinition(
        id="api_generator",
        name="API Generator",
        type=AgentType.GENERATOR,
        description="Generates API code from analyzed requirements",
        capabilities=[
            AgentCapability(
                name="code_generation",
                description="Generate source code for API endpoints",
                input_types=["structured_requirements"],
                output_types=["source_code"]
            ),
        ],
    ),
    AgentDefinition(
        id="api_reviewer",
        name="API Reviewer",
        type=AgentType.REVIEWER,
        description="Reviews generated API code for quality and security",
        capabilities=[
            AgentCapability(
                name="code_review",
                description="Review generated code for issues",
                input_types=["source_code"],
                output_types=["review_results"]
            ),
        ],
    ),
]


# ─── Export all types ──────────────────────────────────────────────────

__all__ = [
    "AgentType",
    "AgentCapability",
    "AgentDefinition",
    "AgentTask",
    "DEFAULT_AGENT_DEFINITIONS",
]