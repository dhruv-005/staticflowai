"""StaticFlowAI Backend Code Generation Engine - Minimal Stub"""
from pydantic import BaseModel
from pydantic import Field
from pydantic import validator

from typing import Optional, List, Dict, Any, Tuple
import json
import hashlib


# ─── Generated File Schema ────────────────────────────────────────────

class GeneratedFile(BaseModel):
    """A generated source file."""
    filename: str = Field(description="Output file path/name")
    content: str = Field(description="Generated source code")
    description: str = Field(description="File description")
    checksum: Optional[str] = Field(default=None, description="File hash")
    generation_order: int = Field(default=0, description="Generation order")
    template_version: str = Field(default="1.0.0", description="Template version")


# ─── Backend Service Configuration ────────────────────────────────────

class BackendServiceConfig(BaseModel):
    """Configuration for backend service generation."""
    framework: str = Field(default="fastapi", description="Backend framework")
    database_type: str = Field(default="postgresql", description="Database type")
    api_version: str = Field(default="v1", description="API version")
    project_name: str = Field(description="Project name")
    authentication: str = Field(default="jwt", description="Authentication method")
    authorization: str = Field(default="rbac", description="Authorization model")
    generate_readme: bool = Field(default=True, description="Generate README")
    generate_tests: bool = Field(default=True, description="Generate tests")
    generate_openapi: bool = Field(default=True, description="Generate OpenAPI spec")
    generate_requirements: bool = Field(default=True, description="Generate requirements.txt")
    tenants_enabled: bool = Field(default=False, description="Tenant isolation")

    @validator("framework")
    def validate_framework(cls, v):
        if v not in ["fastapi", "flask"]:
            raise ValueError("Unsupported framework: {}".format(v))
        return v


# ─── Generation Plan Schema ──────────────────────────────────────────

class ResourceField(BaseModel):
    """A field definition for an API resource."""
    name: str = Field(description="Field name")
    type: str = Field(description="Data type")
    description: str = Field(description="Field description")
    required: bool = Field(default=True, description="Whether required")
    unique: bool = Field(default=False, description="Unique constraint")
    nullable: bool = Field(default=False, description="Nullable")
    default: Any = Field(default=None, description="Default value")
    foreign_key: Optional[str] = Field(default=None, description="Foreign key")
    index: bool = Field(default=False, description="Index")
    sensitive: bool = Field(default=False, description="Sensitive data")

    @validator("name")
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Field name cannot be empty")
        return v.strip()

    @validator("type")
    def validate_type(cls, v):
        valid = ["string", "integer", "number", "boolean", "uuid", "text", "json"]
        if v not in valid:
            raise ValueError("Invalid type: {}".format(v))
        return v


class Resource(BaseModel):
    """API resource definition."""
    name: str = Field(description="Resource name")
    description: str = Field(description="Resource description")
    fields: List[ResourceField] = Field(default_factory=list)
    primary_key: str = Field(default="id")
    soft_delete: bool = Field(default=False)
    sensitive_fields: List[str] = Field(default_factory=list)

    def get_field(self, name: str):
        for f in self.fields:
            if f.name == name:
                return f
        return None


class EndpointParameter(BaseModel):
    """API endpoint parameter."""
    name: str = Field(description="Parameter name")
    kind: str = Field(description="Parameter kind: path, query, header, cookie")
    required: bool = Field(default=True, description="Whether required")
    schema_type: str = Field(description="Schema type")
    description: str = Field(description="Parameter description")

    @validator("kind")
    def validate_kind(cls, v):
        if v not in ["path", "query", "header", "cookie"]:
            raise ValueError("Kind must be one of: path, query, header, cookie")
        return v

    @validator("schema_type")
    def validate_schema_type(cls, v):
        valid = ["string", "integer", "number", "boolean"]
        if v not in valid:
            raise ValueError("Schema type must be one of: {}".format(valid))
        return v


class Endpoint(BaseModel):
    """API endpoint definition."""
    method: str = Field(description="HTTP method: GET, POST, PUT, PATCH, DELETE")
    path: str = Field(description="Endpoint path")
    operation_id: str = Field(description="Unique operation ID")
    summary: str = Field(description="Short summary")
    description: str = Field(description="Detailed description")
    tags: List[str] = Field(default_factory=list, description="OpenAPI tags")
    responses: List[Dict[str, Any]] = Field(default_factory=list, description="Response definitions")
    path_parameters: List[EndpointParameter] = Field(default_factory=list, description="Path parameters")
    query_parameters: List[EndpointParameter] = Field(default_factory=list, description="Query parameters")
    request_body: Optional[Dict[str, Any]] = Field(default=None, description="Request body")
    authentication: str = Field(default="jwt", description="Authentication")
    authorization: str = Field(default="rbac", description="Authorization")
    rate_limit: Optional[int] = Field(default=None, description="Rate limit per minute")

    @validator("method")
    def validate_method(cls, v):
        valid = ["GET", "POST", "PUT", "PATCH", "DELETE"]
        if v not in valid:
            raise ValueError("Method must be one of: {}".format(valid))
        return v


class ServicePlan(BaseModel):
    """Service-layer generation plan."""
    service_name: str = Field(description="Service class name")
    methods: List[str] = Field(default_factory=list, description="CRUD methods")
    description: str = Field(description="Service description")

    class Extra:
        extra = "ignore"


class GenerationPlan(BaseModel):
    """Complete generation plan."""
    project_name: str = Field(description="Generated project name")
    api_version: str = Field(description="API version prefix")
    authentication: str = Field(default="jwt", description="Authentication")
    authorization: str = Field(default="rbac", description="Authorization")
    tenants_enabled: bool = Field(default=False, description="Tenant isolation")
    resources: List[Resource] = Field(default_factory=list, description="Resource definitions")
    endpoints: List[Endpoint] = Field(default_factory=list, description="Endpoint definitions")
    extra_config: Dict[str, Any] = Field(default_factory=dict, description="Extra config")


# ─── File Manifest ───────────────────────────────────────────────────

class FileManifest(BaseModel):
    """Manifest tracking generated artifacts."""
    project_name: str = Field(default="unnamed-project", description="Project name")
    framework: str = Field(default="fastapi", description="Backend framework")
    manifest_id: str = Field(default_factory=lambda: __import__("uuid").uuid4().hex[:12])
    generated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    template_version: str = Field(default="1.0.0")
    files: List[GeneratedFile] = Field(default_factory=list)
    total_checksum: Optional[str] = Field(default=None, description="SHA-256 combined")
    size_bytes: int = Field(default=0, description="Total size in bytes")

    def add_file(self, file: GeneratedFile) -> None:
        self.files.append(file)
        all_checksums = [f.checksum for f in self.files if f.checksum]
        if all_checksums:
            self.total_checksum = hashlib.sha256("".join(all_checksums).encode()).hexdigest()
        self.size_bytes = sum(len(f.content.encode("utf-8")) for f in self.files)


# ─── Code Generation Engine ──────────────────────────────────────────

class BackendCodeGenerationService:
    """Service for generating backend source code from API plans."""

    def __init__(self):
        self.manifest = FileManifest()

    def validate_plan(self, plan: GenerationPlan) -> Tuple[bool, List[str]]:
        """Validate the generation plan. Returns (is_valid, errors)."""
        errors: List[str] = []

        if not plan.project_name or not plan.project_name.strip():
            errors.append("Project name cannot be empty")

        if not plan.api_version:
            errors.append("API version cannot be empty")

        return (len(errors) == 0, errors)

    def generate_backend_code(self, config: BackendServiceConfig, plan: GenerationPlan) -> Tuple[List[GeneratedFile], Optional[str]]:
        """Generate backend source code from a validated plan."""
        self.manifest = FileManifest(project_name=config.project_name, framework=config.framework)

        try:
            is_valid, errors = self.validate_plan(plan)
            if not is_valid:
                return [], "; ".join(errors)

            files: List[GeneratedFile] = []

            # Add configuration file
            config_content = "# {project_name} Configuration\n\nfrom pydantic import BaseModel\n\nclass Settings(BaseModel):\n    project_name = '{project_name}'\n    environment = 'development'\n    debug = True\n    api_version = '{api_version}'\n    database_url = 'postgresql://localhost/{project_name}'\n    api_v1_str = '/api/v1'\n    secret_key = 'change-this-to-a-secure-key'\n    algorithm = 'HS256'\n    access_token_expire_minutes = 15\n    host = '0.0.0.0'\n    port = 8000\n\nsettings = Settings()".format(
                project_name=config.project_name, api_version=config.api_version
            )

            files.append(GeneratedFile(
                filename="configuration.py",
                content=config_content,
                description="Application configuration",
                generation_order=1,
                template_version="1.0.0"
            ))

            # Add main.py
            main_content = "# Main Application\n\nfrom fastapi import FastAPI\n\napp = FastAPI(\n    title='{project_name} API',\n    description='AI-powered API Engineering platform',\n    version='{api_version}'\n)\n\n@app.get('/api/health', tags=['health'])\nasync def health_check():\n    return {'status': 'ok'}" .format(
                project_name=config.project_name, api_version=config.api_version
            )

            files.append(GeneratedFile(
                filename="main.py",
                content=main_content,
                description="Application entry point",
                generation_order=2,
                template_version="1.0.0"
            ))

            # Add README (simplified)
            readme_content = "# {project_name} API\n\nDescription: AI-powered API Engineering platform.\n\nSetup:\n- Python 3.11+\n- PostgreSQL\n\nInstallation:\n```bash\npip install -r requirements.txt\ncreatedb {project_name}\n```\n\nRunning:\nuvicorn main:app --reload".format(
                project_name=config.project_name, api_version=config.api_version
            ),

            files.append(GeneratedFile(
                filename="README.md",
                content=readme_content,
                description="Project README",
                generation_order=3,
                template_version="1.0.0"
            ))

            # Update manifest
            self.manifest.size_bytes = sum(len(f.content.encode("utf-8")) for f in self.manifest.files)
            all_checksums = [f.checksum for f in self.manifest.files if f.checksum]
            if all_checksums:
                self.manifest.total_checksum = hashlib.sha256("".join(all_checksums).encode()).hexdigest()

            return files, None

        except Exception as e:
            return [], "Generation failed: {}".format(str(e))