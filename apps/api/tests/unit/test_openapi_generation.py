"""StaticFlowAI OpenAPI Generation Unit Tests"""

import sys
sys.path.insert(0, '/workspaces/staticflowai/apps/api')

from apps.api.app.services.openapi_generation import (
    OpenAPISpecification,
    OpenAPIInfo,
    OpenAPITag,
    OpenAPIGenerationService,
)


def test_openapi_info():
    """Test OpenAPIInfo model."""
    info = OpenAPIInfo(
        title="Test API",
        description="A test API",
        version="1.0.0",
    )
    assert info.title == "Test API"
    assert info.description == "A test API"
    assert info.version == "1.0.0"


def test_openapi_tag():
    """Test OpenAPITag model."""
    tag = OpenAPITag(name="users", description="User operations")
    assert tag.name == "users"
    assert tag.description == "User operations"


def test_openapi_specification():
    """Test OpenAPISpecification model."""
    spec = OpenAPISpecification(
        openapi="1.0.0",
        info=OpenAPIInfo(title="Test API", description="A test API", version="1.0.0"),
    )
    assert spec.openapi == "1.0.0"
    assert spec.info.title == "Test API"


def test_openapi_generation_service():
    """Test OpenAPIGenerationService can be instantiated."""
    service = OpenAPIGenerationService()
    assert service is not None


def test_generate_specification():
    """Test OpenAPI generation service generates specification."""
    service = OpenAPIGenerationService()
    spec = service.generate_specification(
        title="E-commerce API",
        description="An e-commerce API",
        version="1.0.0",
        tags=["users", "products", "orders"]
    )
    assert spec.info.title == "E-commerce API"
    assert "users" in [t.name for t in spec.tags]
    assert "products" in [t.name for t in spec.tags]
    assert "orders" in [t.name for t in spec.tags]


def test_imports():
    """Test that all OpenAPI generation modules can be imported."""
    from apps.api.app.services.openapi_generation import (
        OpenAPISpecification,
        OpenAPIInfo,
        OpenAPITag,
        OpenAPIGenerationService,
    )
    print("All OpenAPI generation imports successful")
