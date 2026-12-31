"""StaticFlowAI API Endpoint Design Service"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator


# ─── Endpoint Parameter Schemas ───────────────────────────────────────

class EndpointParameter(BaseModel):
    """A parameter for an API endpoint."""
    name: str = Field(description="Parameter name")
    in_: str = Field(description="Parameter location: path, query, header")
    required: bool = Field(default=True, description="Whether the parameter is required")
    schema_type: str = Field(description="Schema type: string, integer, number, boolean, array")
    description: str = Field(description="Parameter description")
    schema_format: Optional[str] = Field(
        default=None, description="Format: int32, int64, float, date, date-time, byte"
    )

    @validator("in_")
    def validate_in_(cls, v):
        if v not in ["path", "query", "header"]:
            raise ValueError("in_ must be one of: path, query, header")
        return v

    @validator("schema_type")
    def validate_schema_type(cls, v):
        valid_types = ["string", "integer", "number", "boolean"]
        if v not in valid_types:
            raise ValueError("schema_type must be one of: {}".format(valid_types))
        return v


class EndpointResponse(BaseModel):
    """A response definition for an API endpoint."""
    status_code: str = Field(description="HTTP status code")
    description: str = Field(description="Response description")
    schema_type: str = Field(description="Response schema type")
    model_name: Optional[str] = Field(
        default=None, description="Pydantic model name"
    )

    @validator("status_code")
    def validate_status_code(cls, v):
        import re
        if not re.match(r"^\d{3}$", v):
            raise ValueError("status_code must be a 3-digit HTTP status code")
        return v


# ─── Endpoint Definition Schema ───────────────────────────────────────

class EndpointDefinition(BaseModel):
    """A complete API endpoint definition."""
    method: str = Field(description="HTTP method: GET, POST, PUT, PATCH, DELETE")
    path: str = Field(description="Endpoint path")
    operation_id: str = Field(description="Unique operation identifier")
    summary: str = Field(description="Short summary")
    description: str = Field(description="Detailed description")
    tags: List[str] = Field(default_factory=list, description="OpenAPI tags")
    authentication: str = Field(
        default="jwt", description="Authentication requirement"
    )
    authorization: str = Field(
        default="rbac", description="Authorization requirement"
    )
    path_parameters: List[EndpointParameter] = Field(
        default_factory=list, description="Path parameters"
    )
    query_parameters: List[EndpointParameter] = Field(
        default_factory=list, description="Query parameters"
    )
    request_body: Optional[Dict[str, Any]] = Field(
        default=None, description="Request body schema"
    )
    responses: List[EndpointResponse] = Field(
        default_factory=list, description="Response definitions"
    )
    success_status_code: int = Field(
        default=200, description="Success HTTP status code"
    )
    error_status_codes: List[int] = Field(
        default_factory=list, description="Error HTTP status codes"
    )
    validation_rules: List[str] = Field(
        default_factory=list, description="Validation rules"
    )
    rate_limit: Optional[int] = Field(
        default=None, description="Rate limit per minute"
    )

    @validator("method")
    def validate_method(cls, v):
        valid_methods = ["GET", "POST", "PUT", "PATCH", "DELETE"]
        if v not in valid_methods:
            raise ValueError("method must be one of: {}".format(valid_methods))
        return v

    def to_openapi_path_item(self) -> Dict[str, Any]:
        """Convert to OpenAPI PathItem object."""
        method_lower = self.method.lower()

        path_item = {}

        # Build operation object
        operation = {
            "operationId": self.operation_id,
            "summary": self.summary,
            "description": self.description,
            "tags": self.tags,
            "parameters": [],
            "responses": {},
        }

        # Add path parameters
        for param in self.path_parameters:
            param_obj = {
                "name": param.name,
                "in": param.in_,
                "required": param.required,
                "schema": {
                    "type": param.schema_type,
                },
            }
            if param.schema_format:
                param_obj["schema"]["format"] = param.schema_format
            operation["parameters"].append(param_obj)

        # Add query parameters
        for param in self.query_parameters:
            param_obj = {
                "name": param.name,
                "in": param.in_,
                "required": param.required,
                "schema": {
                    "type": param.schema_type,
                },
            }
            if param.schema_format:
                param_obj["schema"]["format"] = param.schema_format
            operation["parameters"].append(param_obj)

        # Add request body
        if self.request_body:
            operation["requestBody"] = {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": self.request_body.get("schema_type", "object")
                        }
                    }
                },
            }

        # Add response definitions
        for response in self.responses:
            response_obj = {
                "description": response.description,
            }
            if response.schema_type:
                response_obj["content"] = {
                    "application/json": {
                        "schema": {
                            "type": response.schema_type,
                        }
                    }
                }
            operation["responses"][response.status_code] = response_obj

        # Add to path item
        path_item[self.method.lower()] = operation

        return path_item


# ─── Endpoint Design Service ──────────────────────────────────────────

class EndpointDesignService:
    """Service for designing API endpoints from resource schemas."""

    def __init__(self):
        self.prompt_templates = self._load_prompt_templates()

    def _load_prompt_templates(self) -> Dict[str, str]:
        """Load prompt templates for endpoint design."""
        return {
            "endpoint_design": """
Design API endpoints for the following API resource schema.

Resources: {resources}
Relationships: {relationships}
Authentication: {auth_method}
Authorization: {auth_model}

For each resource, generate endpoints with:
1. HTTP method (GET, POST, PUT, PATCH, DELETE)
2. Path (e.g., /api/v1/{resource_name}, /api/v1/{resource_name}/{resource_id})
3. Operation ID (e.g., list_{resource_name}, get_{resource_name}, create_{resource_name})
4. Summary and description
5. Tags
6. Authentication requirement
7. Authorization requirement
8. Path parameters (resource IDs, organization IDs, etc.)
9. Query parameters (pagination, filtering, sorting)
10. Request body (for create/update endpoints)
11. Response schemas (success and error responses)
12. Success status codes
13. Error status codes
14. Validation rules
15. Rate limit considerations

Format as JSON array of endpoint definitions. Be thorough and follow
REST conventions. Use the existing StaticFlowAI API patterns.
""",
        }

    def design_endpoints(
        self,
        resources: List[Dict[str, Any]],
        relationships: List[Dict[str, Any]],
        auth_method: str = "jwt",
        auth_model: str = "rbac",
    ) -> List[EndpointDefinition]:
        """
        Design API endpoints from resource schemas.
        
        Args:
            resources: List of resource definitions
            relationships: List of relationship definitions
            auth_method: Authentication method
            auth_model: Authorization model
            
        Returns:
            List[EndpointDefinition]: Designed API endpoints
        """
        # Build the prompt
        resources_str = ". ".join(
            [r.get("name", "") for r in resources]
        ) or "Not specified"
        relationships_str = ". ".join(
            ["{}: {} -> {}".format(
                r.get("from_resource", ""),
                r.get("type", ""),
                r.get("to_resource", "")
            ) for r in relationships]
        ) or "None"
        
        prompt = self.prompt_templates["endpoint_design"].format(
            resources=resources_str,
            relationships=relationships_str,
            auth_method=auth_method,
            auth_model=auth_model,
        )
        
        # Execute through gateway
        endpoints = self._execute_through_gateway(prompt)
        
        return endpoints
    
    def _execute_through_gateway(self, prompt: str) -> List[EndpointDefinition]:
        """Execute the endpoint design request through the AI Gateway."""
        from ai.gateway.gateway import AIOrchestration, AIRequest
        from ai.gateway import DEFAULT_AI_PROVIDER, DEFAULT_AI_MODEL
        
        orchestration = AIOrchestration()
        
        ai_request = AIRequest(
            model=DEFAULT_AI_MODEL,
            provider=DEFAULT_AI_PROVIDER,
            system=None,
            messages=[prompt],
            temperature=0.0,
            max_tokens=8192,
        )
        
        try:
            ai_response = orchestration.process_request(ai_request)
        except Exception as e:
            print(f"AI Gateway error in endpoint design: {str(e)}")
            # Return default endpoints
            return [
                EndpointDefinition(
                    method="GET",
                    path="/api/v1/{resource}",
                    operation_id="list_{resource}",
                    summary="List {resource}",
                    description="List all {resource}",
                    tags=["{resource}"],
                    authentication="jwt",
                    authorization="rbac",
                )
            ]
        
        return self._parse_endpoint_response(ai_response)
    
    def _parse_endpoint_response(self, ai_response: Any) -> List[EndpointDefinition]:
        """Parse the AI response into EndpointDefinition objects."""
        import json
        import re
        
        content = ""
        if hasattr(ai_response, 'choices') and ai_response.choices:
            choice = ai_response.choices[0]
            if hasattr(choice, 'message') and hasattr(choice.message, 'content'):
                content = choice.message.content
        
        if not content:
            return []
        
        # Try to find JSON array
        json_match = re.search(r'\[.*\]', content, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group())
                if isinstance(data, list):
                    endpoints = []
                    for item in data:
                        if isinstance(item, dict):
                            endpoint = EndpointDefinition(
                                method=item.get("method", "GET"),
                                path=item.get("path", "/api/v1/{resource}"),
                                operation_id=item.get("operation_id", "list_{resource}"),
                                summary=item.get("summary", "List {resource}"),
                                description=item.get("description", "List {resource}"),
                                tags=item.get("tags", []),
                                authentication=item.get("authentication", "jwt"),
                                authorization=item.get("authorization", "rbac"),
                                path_parameters=item.get("path_parameters", []),
                                query_parameters=item.get("query_parameters", []),
                                request_body=item.get("request_body"),
                                responses=item.get("responses", []),
                                success_status_code=item.get("success_status_code", 200),
                                error_status_codes=item.get("error_status_codes", []),
                                validation_rules=item.get("validation_rules", []),
                                rate_limit=item.get("rate_limit"),
                            )
                            endpoints.append(endpoint)
                    return endpoints
            except (json.JSONDecodeError, ValueError, KeyError) as e:
                print(f"Could not parse endpoint data: {str(e)}")
        
        # Return empty list on parse failure
        return []
