"""StaticFlowAI Architecture Planning Service"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator


# ─── Architecture Plan Schemas ────────────────────────────────────────

class ArchitecturePlan(BaseModel):
    """A complete architecture plan for an API project."""
    architecture_style: str = Field(
        default="rest", description="API architecture style"
    )
    backend_framework: str = Field(
        default="fastapi", description="Backend framework"
    )
    database_type: str = Field(
        default="postgresql", description="Database type"
    )
    api_version: str = Field(
        default="v1", description="API version"
    )
    authentication: str = Field(
        default="jwt", description="Authentication method"
    )
    authorization: str = Field(
        default="rbac", description="Authorization model"
    )
    error_handling: str = Field(
        default="structured", description="Error handling approach"
    )
    validation: str = Field(
        default="pydantic", description="Validation approach"
    )
    logging: str = Field(
        default="structlog", description="Logging framework"
    )
    observability: str = Field(
        default="metrics", description="Observability setup"
    )
    versioning: str = Field(
        default="url-path", description="Versioning strategy"
    )
    testing: str = Field(
        default="pytest", description="Testing framework"
    )
    modules: List[str] = Field(
        default_factory=list, description="Application modules"
    )
    resource_boundaries: Dict[str, Any] = Field(
        default_factory=dict, description="Resource boundary definitions"
    )
    service_boundaries: Dict[str, Any] = Field(
        default_factory=dict, description="Service boundary definitions"
    )
    suggested_deployment: str = Field(
        default="docker", description="Suggested deployment target"
    )

    @validator("architecture_style")
    def validate_architecture_style(cls, v):
        if v not in ["rest", "grpc", "graphql", "ttrpg"]:
            raise ValueError(
                f"Unsupported architecture style: {v}. "
                "Supported: rest, grpc, graphql, ttrpg"
            )
        return v

    @validator("backend_framework")
    def validate_backend_framework(cls, v):
        if v not in ["fastapi", "flask", "django", "express", "fastapi-async"]:
            raise ValueError(
                f"Unsupported backend framework: {v}. "
                "Supported: fastapi, flask, django, express, fastapi-async"
            )
        return v


# ─── Architecture Planning Service ────────────────────────────────────

class ArchitecturePlanningService:
    """Service for generating architecture plans from requirements."""

    def __init__(self):
        self.prompt_templates = self._load_prompt_templates()

    def _load_prompt_templates(self) -> Dict[str, str]:
        """Load prompt templates for architecture planning."""
        return {
            "architecture_planning": """
Generate an architecture plan for the following API requirement analysis.

Functional requirements: {functional_reqs}
Non-functional requirements: {non_functional_reqs}
API resources: {api_resources}
Relationships: {relationships}
Security requirements: {security_reqs}
Ambiguities: {ambiguities}
Missing decisions: {missing_decisions}
Assumptions: {assumptions}

Please generate a comprehensive architecture plan including:

1. ARCHITECTURE STYLE - REST, GraphQL, gRPC, or other
2. BACKEND FRAMEWORK - FastAPI, Flask, Django, Express, etc.
3. DATABASE SELECTION - PostgreSQL, MongoDB, SQLite, etc.
4. APPLICATION MODULES - Separate concerns (routes, services, repositories, etc.)
5. RESOURCE BOUNDARIES - Define ownership and responsibilities for each resource
6. SERVICE BOUNDARIES - Define service layers and their interactions
7. AUTHENTICATION ARCHITECTURE - JWT, API key, OAuth2, session-based, etc.
8. AUTHORIZATION ARCHITECTURE - RBAC, resource-owned, scope-based, etc.
9. ERROR-HANDLING APPROACH - Structured errors, problem details, etc.
10. VALIDATION APPROACH - Pydantic schemas, JSON schema, etc.
11. LOGGING AND OBSERVABILITY - Structured logging, metrics, tracing, etc.
12. VERSIONING STRATEGY - URL path, header, content negotiation, etc.
13. TESTING STRATEGY - Unit tests, integration tests, contract tests, etc.
14. SUGGESTED DEPLOYMENT - Docker, Kubernetes, serverless, etc.

Return the result as a structured object that can be parsed and validated.
Be pragmatic and choose technologies that have actual generation templates.
Do not advertise unsupported framework choices.
Do not invent requirements that are not supported by the user prompt.
"""
        }

    def generate_plan(
        self,
        analysis: dict,
        backend_framework: str = "fastapi",
        database_type: str = "postgresql",
    ) -> ArchitecturePlan:
        """
        Generate an architecture plan from requirement analysis.
        
        Args:
            analysis: The requirement analysis results
            backend_framework: Preferred backend framework
            database_type: Preferred database type
            
        Returns:
            ArchitecturePlan: The generated architecture plan
        """
        # Build the analysis summary for the prompt
        func_reqs = ". ".join(
            [r.get("name", "") for r in analysis.get("functional_requirements", [])]
        ) or "Not specified"
        nf_reqs = ". ".join(
            [r.get("name", "") for r in analysis.get("non_functional_requirements", [])]
        ) or "Not specified"
        resources = ". ".join(
            [r.get("name", "") for r in analysis.get("api_resources", [])]
        ) or "Not specified"
        relationships = ". ".join(
            [f"{r.get('from_resource', '')}->{r.get('to_resource', '')}"
             for r in analysis.get("relationships", [])]
        ) or "Not specified"
        security = analysis.get("security_requirements", {}).get(
            "auth_method", "jwt"
        ) or "jwt"
        ambiguities = ". ".join(
            [a.get("question", "") for a in analysis.get("ambiguities", [])]
        ) or "None"
        missing = ". ".join(analysis.get("missing_decisions", [])) or "None"
        assumptions = ". ".join(analysis.get("assumptions", [])) or "None"
        
        # Build the prompt
        prompt = self.prompt_templates["architecture_planning"].format(
            functional_reqs=func_reqs,
            non_functional_reqs=nf_reqs,
            api_resources=resources,
            relationships=relationships,
            security_reqs=security,
            ambiguities=ambiguities,
            missing_decisions=missing,
            assumptions=assumptions,
        )
        
        # Use the AI Gateway orchestration for structured output
        plan = self._execute_through_gateway(prompt, backend_framework, database_type)
        
        # Validate and return
        return plan
    
    def _execute_through_gateway(
        self, prompt: str, backend_framework: str, database_type: str
    ) -> ArchitecturePlan:
        """Execute the architecture planning request through the AI Gateway."""
        # Import here to avoid circular imports at module load time
        from ai.gateway.gateway import AIOrchestration, AIRequest
        from ai.gateway import DEFAULT_AI_PROVIDER, DEFAULT_AI_MODEL
        
        orchestration = AIOrchestration()
        
        # Create the AI request
        ai_request = AIRequest(
            model=DEFAULT_AI_MODEL,
            provider=DEFAULT_AI_PROVIDER,
            system=None,
            messages=[prompt],
            temperature=0.0,
            max_tokens=4096,
        )
        
        # Process through orchestration
        try:
            ai_response = orchestration.process_request(ai_request)
        except Exception as e:
            # Fallback to default plan if AI fails
            print(f"AI Gateway error in architecture planning: {str(e)}")
            return ArchitecturePlan(
                architecture_style="rest",
                backend_framework=backend_framework,
                database_type=database_type,
            )
        
        # Parse the response
        plan = self._parse_architecture_response(ai_response)
        
        # Override with user preferences if AI failed or returned unsupported values
        if plan.backends_framework not in ["fastapi", "flask", "django", "express"]:
            plan = plan.copy(update={"backend_framework": backend_framework})
        if plan.database_type not in ["postgresql", "mysql", "sqlite", "mongodb"]:
            plan = plan.copy(update={"database_type": database_type})
        
        return plan
    
    def _parse_architecture_response(self, ai_response: Any) -> ArchitecturePlan:
        """Parse the AI response into an ArchitecturePlan."""
        import json
        
        # Try to extract JSON from the response
        content = ""
        if hasattr(ai_response, 'choices') and ai_response.choices:
            choice = ai_response.choices[0]
            if hasattr(choice, 'message') and hasattr(choice.message, 'content'):
                content = choice.message.content
        
        if not content:
            return ArchitecturePlan()
        
        # Try to parse as JSON
        try:
            # Find JSON in the response
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return self._data_to_architecture_plan(data)
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            print(f"Could not parse architecture response as JSON: {str(e)}")
        
        # Return default plan on parse failure
        return ArchitecturePlan(
            architecture_style="rest",
            backend_framework="fastapi",
            database_type="postgresql",
        )
    
    def _data_to_architecture_plan(self, data: dict) -> ArchitecturePlan:
        """Convert a dictionary to an ArchitecturePlan."""
        return ArchitecturePlan(
            architecture_style=data.get("architecture_style", "rest"),
            backend_framework=data.get("backend_framework", "fastapi"),
            database_type=data.get("database_type", "postgresql"),
            api_version=data.get("api_version", "v1"),
            authentication=data.get("authentication", "jwt"),
            authorization=data.get("authorization", "rbac"),
            error_handling=data.get("error_handling", "structured"),
            validation=data.get("validation", "pydantic"),
            logging=data.get("logging", "structlog"),
            observability=data.get("observability", "metrics"),
            versioning=data.get("versioning", "url-path"),
            testing=data.get("testing", "pytest"),
            modules=data.get("modules", []),
            resource_boundaries=data.get("resource_boundaries", {}),
            service_boundaries=data.get("service_boundaries", {}),
            suggested_deployment=data.get("suggested_deployment", "docker"),
        )
