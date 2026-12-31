"""StaticFlowAI API Contract Definitions"""

from typing import Optional, List, Dict, Any, Union, Literal
from pydantic import BaseModel, Field, validator


# ─── Endpoint Contracts ────────────────────────────────────────────────

class EndpointParameter(BaseModel):
    """API endpoint parameter definition."""
    name: str = Field(..., description="Parameter name")
    in_: str = Field(..., description="Parameter location: path, query, header, body")
    required: bool = Field(default=False, description="Whether parameter is required")
    schema_type: str = Field(..., description="Schema type: string, integer, boolean, object, array")
    description: Optional[str] = Field(default=None, description="Parameter description")
    default: Optional[Any] = Field(default=None, description="Default value")


class EndpointResponse(BaseModel):
    """API endpoint response definition."""
    status_code: str = Field(..., description="HTTP status code")
    description: str = Field(..., description="Response description")
    schema_type: str = Field(default="object", description="Response schema type")


class EndpointContract(BaseModel):
    """API endpoint contract definition."""
    method: str = Field(..., description="HTTP method: GET, POST, PUT, DELETE, PATCH")
    path: str = Field(..., description="Endpoint path")
    operation_id: str = Field(..., description="Unique operation identifier")
    summary: str = Field(..., description="Endpoint summary")
    description: Optional[str] = Field(default=None, description="Endpoint description")
    tags: List[str] = Field(default_factory=list, description="Endpoint tags")
    authentication: Optional[str] = Field(
        default=None, description="Authentication method: jwt, api_key, none"
    )
    authorization: Optional[str] = Field(
        default=None, description="Authorization check: rbac, owner, member"
    )
    path_parameters: List[EndpointParameter] = Field(default_factory=list)
    query_parameters: List[EndpointParameter] = Field(default_factory=list)
    responses: List[EndpointResponse] = Field(default_factory=list)


# ─── OpenAPI Contracts ─────────────────────────────────────────────────

class OpenAPIInfo(BaseModel):
    """OpenAPI specification info."""
    title: str = Field(..., description="API title")
    description: str = Field(..., description="API description")
    version: str = Field(default="1.0.0", description="API version")


class OpenAPITag(BaseModel):
    """OpenAPI tag definition."""
    name: str = Field(..., description="Tag name")
    description: Optional[str] = Field(default=None, description="Tag description")


class OpenAPIContract(BaseModel):
    """OpenAPI specification contract."""
    openapi: str = Field(default="3.1.0", description="OpenAPI version")
    info: OpenAPIInfo = Field(..., description="API info")
    tags: List[OpenAPITag] = Field(default_factory=list, description="API tags")
    endpoints: List[EndpointContract] = Field(default_factory=list)


# ─── API Versioning Contracts ──────────────────────────────────────────

class APIVersionContract(BaseModel):
    """API version contract definition."""
    version: str = Field(..., description="API version string")
    status: Literal["draft", "active", "deprecated", "retired"] = Field(
        default="active", description="Version status"
    )
    description: Optional[str] = Field(
        default=None, description="Version description"
    )
    deprecated_date: Optional[str] = Field(
        default=None, description="Deprecation date ISO 8601"
    )
    retired_date: Optional[str] = Field(
        default=None, description="Retirement date ISO 8601"
    )


# ─── Export all contracts ──────────────────────────────────────────────

__all__ = [
    "EndpointParameter",
    "EndpointResponse",
    "EndpointContract",
    "OpenAPIInfo",
    "OpenAPITag",
    "OpenAPIContract",
    "APIVersionContract",
]