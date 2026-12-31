"""StaticFlowAI AI Workflow Definitions"""

from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field, validator


# ─── Workflow Types ─────────────────────────────────────────────────────

class WorkflowType:
    """AI workflow type constants."""
    PROMPT_TO_API = "prompt_to_api"
    CODE_GENERATION = "code_generation"
    CODE_REVIEW = "code_review"
    TEST_GENERATION = "test_generation"
    SECURITY_SCAN = "security_scan"


# ─── Workflow Step ──────────────────────────────────────────────────────

class WorkflowStep(BaseModel):
    """AI workflow step definition."""
    id: str = Field(..., description="Step identifier")
    name: str = Field(..., description="Step name")
    agent_id: str = Field(..., description="Agent identifier")
    step_type: str = Field(..., description="Step type")
    input_mapping: Dict[str, str] = Field(
        default_factory=dict, description="Input mapping from previous steps"
    )
    output_mapping: Dict[str, str] = Field(
        default_factory=dict, description="Output mapping to next steps"
    )
    is_required: bool = Field(default=True, description="Whether step is required")
    timeout: Optional[int] = Field(
        default=None, ge=1, description="Step timeout in seconds"
    )


# ─── Workflow Definition ────────────────────────────────────────────────

class WorkflowDefinition(BaseModel):
    """AI workflow definition."""
    id: str = Field(..., description="Workflow identifier")
    name: str = Field(..., description="Workflow name")
    type: str = Field(default=WorkflowType.PROMPT_TO_API, description="Workflow type")
    description: Optional[str] = Field(
        default=None, description="Workflow description"
    )
    steps: List[WorkflowStep] = Field(
        default_factory=list, description="Workflow steps"
    )
    is_active: bool = Field(default=True, description="Whether workflow is active")


# ─── Workflow Execution ─────────────────────────────────────────────────

class WorkflowExecution(BaseModel):
    """AI workflow execution record."""
    id: str = Field(..., description="Execution identifier")
    workflow_id: str = Field(..., description="Workflow identifier")
    status: Literal["pending", "running", "completed", "failed", "cancelled"] = Field(
        default="pending", description="Execution status"
    )
    input_data: Dict[str, Any] = Field(
        default_factory=dict, description="Execution input data"
    )
    output_data: Optional[Dict[str, Any]] = Field(
        default=None, description="Execution output data"
    )
    current_step: Optional[str] = Field(
        default=None, description="Current step identifier"
    )
    completed_steps: List[str] = Field(
        default_factory=list, description="Completed step identifiers"
    )
    error: Optional[str] = Field(
        default=None, description="Error message if failed"
    )


# ─── Default Workflow Definitions ───────────────────────────────────────

DEFAULT_WORKFLOW_DEFINITIONS: List[WorkflowDefinition] = [
    WorkflowDefinition(
        id="prompt_to_api",
        name="Prompt to API Generation",
        type=WorkflowType.PROMPT_TO_API,
        description="Converts natural language prompts to fully functional APIs",
        steps=[
            WorkflowStep(
                id="analyze_requirements",
                name="Analyze Requirements",
                agent_id="requirement_analyzer",
                step_type="analysis",
            ),
            WorkflowStep(
                id="generate_code",
                name="Generate Code",
                agent_id="api_generator",
                step_type="generation",
                input_mapping={"requirements": "analyze_requirements.output"},
            ),
            WorkflowStep(
                id="review_code",
                name="Review Code",
                agent_id="api_reviewer",
                step_type="review",
                input_mapping={"code": "generate_code.output"},
            ),
        ],
    ),
]


# ─── Export all types ──────────────────────────────────────────────────

__all__ = [
    "WorkflowType",
    "WorkflowStep",
    "WorkflowDefinition",
    "WorkflowExecution",
    "DEFAULT_WORKFLOW_DEFINITIONS",
]