"""StaticFlowAI OpenAPI Specification Generation Service"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator


# ─── OpenAPI Info Schema ──────────────────────────────────────────────

class OpenAPIInfo(BaseModel):
    """OpenAPI metadata information."""
    title: str = Field(description="API title")
    description: str = Field(description="API description")
    version: str = Field(description="API version")
    terms_of_service: Optional[str] = Field(
        default=None, description="Terms of service URL"
    )
    contact: Optional[Dict[str, Any]] = Field(
        default=None, description="Contact information"
    )
    license: Optional[Dict[str, Any]] = Field(
        default=None, description="License information"
    )

    @validator("title")
    def validate_title(cls, v):
        if not v or not v.strip():
            raise ValueError("Title cannot be empty")
        return v.strip()

    @validator("version")
    def validate_version(cls, v):
        import re
        if not re.match(r"^v?\d+(\.\d+)?(\.\d+)?$", v):
            raise ValueError("Version must follow semantic versioning (e.g., 1.0.0)")
        return v


# ─── OpenAPI Server Schema ────────────────────────────────────────────

class OpenAPIServer(BaseModel):
    """OpenAPI server configuration."""
    url: str = Field(description="Server URL")
    description: Optional[str] = Field(
        default=None, description="Server description"
    )
    variables: Optional[Dict[str, Any]] = Field(
        default=None, description="Server variables"
    )

    @validator("url")
    def validate_url(cls, v):
        if not v or not v.strip():
            raise ValueError("Server URL cannot be empty")
        return v.strip()


# ─── OpenAPI Security Scheme Schema ─────────────────────────────────

class OpenAPISecurityScheme(BaseModel):
    """OpenAPI security scheme."""
    type: str = Field(description="Security scheme type: http, apiKey, oauth2, openId")
    description: Optional[str] = Field(
        default=None, description="Security scheme description"
    )
    in_: str = Field(
        description="HTTP auth scheme: header, query, cookie"
    )
    name: Optional[str] = Field(
        default=None, description="API key parameter name"
    )
    scheme: Optional[str] = Field(
        default=None, description="HTTP basic/digest auth scheme"
    )
    flows: Optional[Dict[str, Any]] = Field(
        default=None, description="OAuth2 flows"
    )
    openIdUrl: Optional[str] = Field(
        default=None, description="OpenID Connect URL"
    )

    @validator("type")
    def validate_type(cls, v):
        valid_types = ["http", "apiKey", "oauth2", "openId"]
        if v not in valid_types:
            raise ValueError("Security scheme type must be one of: {}".format(valid_types))
        return v


# ─── OpenAPI Tag Schema ──────────────────────────────────────────────

class OpenAPITag(BaseModel):
    """OpenAPI tag definition."""
    name: str = Field(description="Tag name")
    description: str = Field(description="Tag description")

    @validator("name")
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Tag name cannot be empty")
        return v.strip()


# ─── OpenAPI Response Schema ─────────────────────────────────────────

class OpenAPIResponse(BaseModel):
    """OpenAPI response definition."""
    description: str = Field(description="Response description")
    content: Optional[Dict[str, Any]] = Field(
        default=None, description="Response content media types"
    )


# ─── OpenAPI Parameter Schema ────────────────────────────────────────

class OpenAPIParameter(BaseModel):
    """OpenAPI parameter definition."""
    name: str = Field(description="Parameter name")
    in_: str = Field(description="Parameter location: path, query, header, cookie")
    required: bool = Field(default=True, description="Whether parameter is required")
    schema: Dict[str, Any] = Field(description="Parameter schema")
    description: str = Field(description="Parameter description")
    deprecated: bool = Field(default=False, description="Whether parameter is deprecated")
    allowEmptyValue: bool = Field(
        default=False, description="Whether parameter allows empty value"
    )

    @validator("in_")
    def validate_in_(cls, v):
        if v not in ["path", "query", "header", "cookie"]:
            raise ValueError("in_ must be one of: path, query, header, cookie")
        return v


# ─── OpenAPI Request Body Schema ─────────────────────────────────────

class OpenAPIRequestBody(BaseModel):
    """OpenAPI request body definition."""
    description: str = Field(description="Request body description")
    required: bool = Field(default=True, description="Whether request body is required")
    content: Dict[str, Any] = Field(
        description="Media type and schema"
    )


# ─── OpenAPI Component Schemas ───────────────────────────────────────

class OpenAPISchema(BaseModel):
    """OpenAPI reusable schema."""
    type: str = Field(description="Schema type: object, array, string, integer, number, boolean")
    format: Optional[str] = Field(
        default=None, description="Format: int32, int64, float, date, date-time, byte, password"
    )
    title: Optional[str] = Field(default=None, description="Schema title")
    description: Optional[str] = Field(default=None, description="Schema description")
    properties: Optional[Dict[str, Any]] = Field(
        default=None, description="Schema properties (for objects)"
    )
    items: Optional[Dict[str, Any]] = Field(
        default=None, description="Items schema (for arrays)"
    )
    additionalProperties: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional properties schema"
    )
    required: Optional[List[str]] = Field(
        default=None, description="Required property names"
    )
    discriminator: Optional[Dict[str, Any]] = Field(
        default=None, description="Discriminator for polymorphic models"
    )


# ─── OpenAPI Security Requirement Schema ─────────────────────────────

class OpenAPISecurityRequirement(BaseModel):
    """OpenAPI security requirement."""
    scopes: Optional[List[str]] = Field(
        default=None, description="OAuth2 scopes required"
    )
    name: Optional[str] = Field(
        default=None, description="Named security scheme"
    )


# ─── Full OpenAPI Specification ──────────────────────────────────────

class OpenAPISpecification(BaseModel):
    """Complete OpenAPI 3.1 specification."""
    openapi: str = Field(
        default="1.0.0", description="OpenAPI version string"
    )
    info: OpenAPIInfo = Field(description="API metadata")
    servers: List[OpenAPIServer] = Field(
        default_factory=list, description="Server configurations"
    )
    paths: Dict[str, Any] = Field(
        default_factory=dict, description="API paths and operations"
    )
    components: Optional[Dict[str, Any]] = Field(
        default=None, description="Shared schemas and security"
    )
    security: Optional[List[OpenAPISecurityRequirement]] = Field(
        default=None, description="Security requirements"
    )
    tags: List[OpenAPITag] = Field(
        default_factory=list, description="Tags used by the API"
    )
    externalDocs: Optional[Dict[str, Any]] = Field(
        default=None, description="External documentation URL"
    )

    @validator("openapi")
    def validate_openapi_version(cls, v):
        if v not in ["1.0.0", "1.1.0", "2.0", "3.0", "3.1"]:
            raise ValueError("Unsupported OpenAPI version: {}".format(v))
        return v


# ─── OpenAPI Specification Generation Service ────────────────────────

class OpenAPIGenerationService:
    """Service for generating OpenAPI specifications from API designs."""

    def _load_prompt_templates(self) -> Dict[str, str]:
        """Load prompt templates for OpenAPI generation."""
        return {
            "openapi_generation": "Generate OpenAPI specification for the given API design."
        }

    def generate_specification(
        self,
        title: str,
        description: str,
        version: str,
        endpoints: List[Dict[str, Any]] = None,
        tags: List[str] = None,
        auth_method: str = "jwt",
        auth_model: str = "rbac",
        servers: List[Dict[str, Any]] = None,
    ) -> OpenAPISpecification:
        """
        Generate an OpenAPI specification from API design parameters.
        """
        # Build a minimal specification directly without AI gateway
        # to avoid gateway dependency issues
        endpoints_str = ""
        if endpoints:
            endpoints_str = ". ".join(
                [e.get("summary", "") for e in endpoints]
            ) or ""

        tags_str = ", ".join(tags or []) or ""

        # Build the specification directly
        info = OpenAPIInfo(
            title=title,
            description=description,
            version=version,
        )

        spec = OpenAPISpecification(
            openapi="1.0.0",
            info=info,
            tags=self._build_tags(tags or []),
        )

        # Add paths if we have endpoints
        if endpoints:
            spec.paths = self._build_paths(endpoints)

        return spec

    def _build_tags(self, tags: List[str]) -> List[OpenAPITag]:
        """Build tag objects from tag names."""
        return [
            OpenAPITag(name=tag, description="")
            for tag in tags
        ]

    def _build_paths(self, endpoints: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Build paths dictionary from endpoint definitions."""
        paths = {}

        for endpoint in endpoints:
            method = endpoint.get("method", "GET").upper()
            path = endpoint.get("path", "/api/v1/{resource}")

            if path not in paths:
                paths[path] = {}

            operation = {
                "operationId": endpoint.get("operation_id", ""),
                "summary": endpoint.get("summary", ""),
                "description": endpoint.get("description", ""),
                "tags": endpoint.get("tags", []),
                "parameters": [],
                "responses": {
                    "200": {
                        "description": "Successful response",
                    }
                },
            }

            # Add security
            operation["security"] = [
                {"auth_method": auth_model}
            ]

            paths[path][method.lower()] = operation

        return paths
