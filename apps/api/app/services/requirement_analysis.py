"""StaticFlowAI Requirement Analysis Service"""

from typing import Optional, List, Dict, Any, Tuple
from pydantic import BaseModel, Field, validator

from sqlalchemy.orm import Session


# ─── Structured Output Schemas ────────────────────────────────────────

class FunctionalRequirement(BaseModel):
    """A functional requirement identified from the API description."""
    name: str = Field(description="Name of the requirement")
    description: str = Field(description="Description of the requirement")
    category: str = Field(default="general", description="Category of requirement")

    @validator("name")
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Requirement name cannot be empty")
        return v.strip()


class NonFunctionalRequirement(BaseModel):
    """A non-functional requirement identified from the API description."""
    name: str = Field(description="Name of the requirement")
    description: str = Field(description="Description of the requirement")
    priority: str = Field(default="medium", description="Priority level: low, medium, high, critical")

    @validator("name")
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Non-functional requirement name cannot be empty")
        return v.strip()


class APIResource(BaseModel):
    """An API resource/entity identified from the description."""
    name: str = Field(description="Resource name")
    description: str = Field(description="Resource description")
    fields: List[Dict[str, Any]] = Field(
        default_factory=list, description="Resource fields"
    )
    data_type: str = Field(default="object", description="Primary data type")

    @validator("name")
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Resource name cannot be empty")
        return v.strip()


class Relationship(BaseModel):
    """A relationship between API resources."""
    type: str = Field(description="Relationship type: one-to-one, one-to-many, many-to-many")
    from_resource: str = Field(description="Source resource")
    to_resource: str = Field(description="Target resource")
    ownership: str = Field(default="none", description="Ownership relationship")


class SecurityRequirement(BaseModel):
    """A security requirement identified from the description."""
    auth_method: str = Field(description="Authentication method")
    authorization_rules: List[str] = Field(
        default_factory=list, description="Authorization rules"
    )
    role_definitions: List[str] = Field(
        default_factory=list, description="Role definitions"
    )
    sensitive_data: List[str] = Field(
        default_factory=list, description="Sensitive data fields"
    )


class Ambiguity(BaseModel):
    """An ambiguity or missing decision that needs clarification."""
    question: str = Field(description="The ambiguity question")
    category: str = Field(
        default="general", description="Category of ambiguity"
    )
    priority: str = Field(
        default="medium", description="Priority: low, medium, high"
    )


class AnalysisResult(BaseModel):
    """Structured result of requirement analysis."""
    functional_requirements: List[FunctionalRequirement] = Field(
        default_factory=list
    )
    non_functional_requirements: List[NonFunctionalRequirement] = Field(
        default_factory=list
    )
    api_resources: List[APIResource] = Field(default_factory=list)
    relationships: List[Relationship] = Field(default_factory=list)
    security_requirements: SecurityRequirement = Field(
        default_factory=SecurityRequirement
    )
    ambiguities: List[Ambiguity] = Field(default_factory=list)
    missing_decisions: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    suggested_architecture: str = Field(
        default="standard-rest", description="Suggested architecture style"
    )


# ─── Requirement Analysis Service ─────────────────────────────────────

class RequirementAnalysisService:
    """Service for analyzing API requirements using AI Gateway."""

    def __init__(self):
        self.prompt_templates = self._load_prompt_templates()

    def _load_prompt_templates(self) -> Dict[str, str]:
        """Load prompt templates for requirement analysis."""
        return {
            "requirement_analysis": """
Analyze the following natural-language API requirement description and extract structured information.

User requirement: {prompt}

Please extract and classify the following information in a structured format:

1. FUNCTIONAL REQUIREMENTS - Identify these common patterns:
   - User registration, authentication, profile management
   - Product/catalog management
   - Order processing, shopping cart, payment status
   - Inventory management
   - Search and filtering
   - Reporting

2. NON-FUNCTIONAL REQUIREMENTS - Identify these patterns:
   - Performance expectations (response time, throughput)
   - Security expectations (auth methods, data protection)
   - Reliability requirements (uptime, error handling)
   - Scalability requirements (concurrent users, data volume)
   - Data retention requirements
   - Observability requirements (logging, metrics)

3. API RESOURCES - Identify entities and resources:
   - User, Product, Order, Payment, Category, Organization
   - Any other resources mentioned

4. RELATIONSHIPS - Identify relationships between resources:
   - One-to-one (e.g., user-profile)
   - One-to-many (e.g., user-orders)
   - Many-to-many (e.g., order-products with categories)
   - Ownership relationships
   - Tenant-scoped relationships

5. SECURITY REQUIREMENTS - Identify:
   - Authentication methods (API key, JWT, OAuth, session-based)
   - Authorization rules (role-based, resource-owned)
   - Role definitions (admin, user, viewer, etc.)
   - Resource ownership policies
   - Sensitive data fields
   - Public vs private endpoints

6. AMBIGUITIES / MISSING DECISIONS - Detect these common gaps:
   - Pagination strategy (offset-based, cursor-based)
   - Authentication method (to be chosen)
   - Currency handling (if applicable)
   - Soft deletion vs hard deletion
   - Data retention policy
   - Administrative permissions structure
   - Missing critical decisions

7. ASSUMPTIONS - Record any assumptions made for proceeding

8. RISKS - Identify potential risks in the requirements

9. SUGGESTED ARCHITECTURE - Recommend an architecture style

Return the result as structured data that can be parsed and validated. Be thorough but do not invent requirements that are not supported by the user prompt. If the prompt is too vague, record ambiguities rather than making up business rules.
""",
        }
        
    def analyze(
        self,
        db: Session,
        organization_id: str,
        user_id: str,
        prompt: str,
        backend_framework: str = "fastapi",
        database_type: str = "postgresql",
    ) -> Tuple[AnalysisResult, dict]:
        """
        Analyze API requirements using the AI Gateway.
        
        Returns a tuple of (analysis_result, metadata).
        """
        # Validate the prompt
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")
        
        if len(prompt) > 10000:
            raise ValueError("Prompt exceeds maximum length of 10000 characters")
        
        # Normalize prompt
        normalized_prompt = " ".join(prompt.split())
        
        # Check tenant isolation
        from apps.api.app.models import Organization, OrganizationMembership
        org = db.query(Organization).filter(Organization.id == organization_id).first()
        if not org:
            raise ValueError(f"Organization {organization_id} not found")
        
        membership = db.query(OrganizationMembership).filter(
            OrganizationMembership.user_id == user_id,
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.is_active == True,
        ).first()
        if not membership:
            raise ValueError("User is not a member of this organization")
        
        # Build the AI request using the orchestration pattern
        from ai.gateway.gateway import AIOrchestration, AIRequest
        from ai.gateway import DEFAULT_AI_PROVIDER, DEFAULT_AI_MODEL
        
        orchestration = AIOrchestration()
        orchestration.set_provider_registry(None)  # Will use default
        
        # Create the analysis prompt
        analysis_prompt = self.prompt_templates["requirement_analysis"].format(
            prompt=prompt
        )
        
        ai_request = AIRequest(
            model=DEFAULT_AI_MODEL,
            provider=DEFAULT_AI_PROVIDER,
            system=None,
            messages=[analysis_prompt],
            temperature=0.0,
            max_tokens=4096,
        )
        
        # Validate the AI request
        if not validate_ai_request(ai_request):
            raise AIRequestValidationError(
                message="Invalid AI request for requirement analysis"
            )
        
        # Process the request through orchestration
        try:
            ai_response = orchestration.process_request(ai_request)
        except Exception as e:
            raise AIInvalidResponseError(
                message=f"AI request failed during requirement analysis: {str(e)}"
            )
        
        # Validate the AI response
        if not validate_ai_response(ai_response.model_dump() if hasattr(ai_response, 'model_dump') else ai_response.model_dump()):
            raise AIStructuredOutputError(
                message="Invalid AI response format from requirement analysis"
            )
        
        # Extract the response content
        choice = ai_response.choices[0] if ai_response.choices else {}
        content = choice.get("message", {}).get("content", "") if hasattr(choice, 'get') else ""
        
        if not content:
            raise AIStructuredOutputError(
                message="Empty content in AI response for requirement analysis"
            )
        
        # Parse the structured response
        analysis_result = self._parse_analysis_response(content)
        
        # Store the analysis in the generation request
        from apps.api.app.models import GenerationRequest
        gen_request = db.query(GenerationRequest).filter(
            GenerationRequest.id == organization_id  # placeholder
        ).first()
        
        # Update the generation request with analysis results
        if gen_request:
            gen_request.architecture_plan = self._serialize_architecture(
                analysis_result.suggested_architecture
            )
            gen_request.resource_definitions = self._serialize_resources(
                analysis_result.api_resources
            )
            gen_request.endpoint_definitions = "[]"  # Will be generated later
            gen_request.validation_results = "{}"
            db.commit()
        
        # Return the result and metadata
        metadata = {
            "prompt": prompt,
            "normalized_prompt": normalized_prompt,
            "backend_framework": backend_framework,
            "database_type": database_type,
            "organization_id": organization_id,
            "analysis_status": "completed",
        }
        
        return analysis_result, metadata
    
    def _parse_analysis_response(self, content: str) -> AnalysisResult:
        """Parse the AI response content into a structured AnalysisResult."""
        # Try to parse as JSON if the content starts with {
        try:
            import json
            data = json.loads(content)
            return self._dict_to_analysis_result(data)
        except (json.JSONDecodeError, ValueError):
            pass
        
        # Try to extract JSON from within the response
        # This handles cases where the model wraps the JSON in text
        import re
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group())
                return self._dict_to_analysis_result(data)
            except (json.JSONDecodeError, ValueError):
                pass
        
        # If we can't parse the response, create a minimal result with ambiguities
        print(f"Could not parse AI response as JSON. Content: {content[:200]}")
        return AnalysisResult(
            ambiguities=[Ambiguity(
                question="Could not parse AI response - using safe defaults",
                priority="high"
            )]
        )
    
    def _dict_to_analysis_result(self, data: dict) -> AnalysisResult:
        """Convert a dictionary to an AnalysisResult."""
        from apps.api.app.services.requirement_analysis import (
            FunctionalRequirement, NonFunctionalRequirement,
            APIResource, Relationship, SecurityRequirement, Ambiguity
        )
        
        func_reqs = []
        for item in data.get("functional_requirements", []):
            func_reqs.append(FunctionalRequirement(
                name=item.get("name", ""),
                description=item.get("description", ""),
                category=item.get("category", "general"),
            ))
        
        nf_reqs = []
        for item in data.get("non_functional_requirements", []):
            nf_reqs.append(NonFunctionalRequirement(
                name=item.get("name", ""),
                description=item.get("description", ""),
                priority=item.get("priority", "medium"),
            ))
        
        resources = []
        for item in data.get("api_resources", []):
            fields = item.get("fields", [])
            resources.append(APIResource(
                name=item.get("name", ""),
                description=item.get("description", ""),
                fields=fields,
                data_type=item.get("data_type", "object"),
            ))
        
        relationships = []
        for item in data.get("relationships", []):
            relationships.append(Relationship(
                type=item.get("type", "one-to-many"),
                from_resource=item.get("from_resource", ""),
                to_resource=item.get("to_resource", ""),
                ownership=item.get("ownership", "none"),
            ))
        
        security = SecurityRequirement(
            auth_method=data.get("security_requirements", {}).get("auth_method", "jwt"),
            authorization_rules=data.get("security_requirements", {}).get(
                "authorization_rules", []
            ) or [],
            role_definitions=data.get("security_requirements", {}).get(
                "role_definitions", []
            ) or [],
            sensitive_data=data.get("security_requirements", {}).get(
                "sensitive_data", []
            ) or [],
        )
        
        ambiguities = []
        for item in data.get("ambiguities", []):
            ambiguities.append(Ambiguity(
                question=item.get("question", ""),
                category=item.get("category", "general"),
                priority=item.get("priority", "medium"),
            ))
        
        missing_decisions = data.get("missing_decisions", [])
        assumptions = data.get("assumptions", [])
        risks = data.get("risks", [])
        
        suggested_architecture = data.get("suggested_architecture", "standard-rest")
        
        return AnalysisResult(
            functional_requirements=func_reqs,
            non_functional_requirements=nf_reqs,
            api_resources=resources,
            relationships=relationships,
            security_requirements=security,
            ambiguities=ambiguities,
            missing_decisions=missing_decisions,
            assumptions=assumptions,
            risks=risks,
            suggested_architecture=suggested_architecture,
        )
    
    def _serialize_architecture(self, architecture: str) -> str:
        """Serialize architecture plan to string."""
        return architecture
    
    def _serialize_resources(self, resources) -> str:
        """Serialize resources to JSON string."""
        import json
        return json.dumps([{
            "name": r.name,
            "description": r.description,
            "fields": r.fields,
            "data_type": r.data_type,
        } for r in resources], default=str)
    
    def detect_ambiguities(
        self,
        analysis: AnalysisResult
    ) -> List[Ambiguity]:
        """Detect and list ambiguities from the analysis."""
        ambiguities = []
        
        # Check for missing authentication
        has_auth = any(
            "auth" in str(r).lower() or "authentication" in str(r).lower()
            for r in analysis.non_functional_requirements
        )
        if not has_auth:
            ambiguities.append(Ambiguity(
                question="Authentication method not specified - which auth method should be used?",
                category="security",
                priority="high"
            ))
        
        # Check for missing pagination
        has_pagination = any(
            "pagination" in str(r).lower() or "page" in str(r).lower()
            for r in analysis.non_functional_requirements
        )
        if not has_pagination:
            ambiguities.append(Ambiguity(
                question="Pagination strategy not specified - offset-based or cursor-based?",
                category="data-management",
                priority="medium"
            ))
        
        # Check for missing data retention
        has_retention = any(
            "retention" in str(r).lower() or "retention" in str(r).lower()
            for r in analysis.non_functional_requirements
        )
        if not has_retention:
            ambiguities.append(Ambiguity(
                question="Data retention policy not specified - how long should data be kept?",
                category="data-management",
                priority="medium"
            ))
        
        # Check for soft deletion
        has_soft_delete = any(
            "soft" in str(r).lower() or "delete" in str(r).lower()
            for r in analysis.functional_requirements
        )
        if not has_soft_delete:
            ambiguities.append(Ambiguity(
                question="Soft deletion not specified - should records be softly deleted?",
                category="data-management",
                priority="low"
            ))
        
        # Check for currency (if payment-related)
        has_currency = any(
            "payment" in str(r).lower() or "currency" in str(r).lower()
            for r in analysis.functional_requirements
        )
        if not has_currency:
            ambiguities.append(Ambiguity(
                question="Currency handling not specified - what currency will be used?",
                category="business",
                priority="medium"
            ))
        
        return ambiguities
