"""StaticFlowAI Endpoint Design Unit Tests"""

import sys
sys.path.insert(0, '/workspaces/staticflowai/apps/api')

from apps.api.app.services.endpoint_design import (
    EndpointDefinition,
    EndpointParameter,
    EndpointResponse,
    EndpointDesignService,
)


def test_endpoint_definition():
    """Test EndpointDefinition model."""
    endpoint = EndpointDefinition(
        method="GET",
        path="/api/v1/users",
        operation_id="list_users",
        summary="List users",
        description="List all users",
        tags=["users"],
        authentication="jwt",
        authorization="rbac",
    )
    assert endpoint.method == "GET"
    assert endpoint.path == "/api/v1/users"
    assert endpoint.operation_id == "list_users"
    assert endpoint.summary == "List users"
    assert endpoint.tags == ["users"]
    assert endpoint.authentication == "jwt"


def test_endpoint_parameter():
    """Test EndpointParameter model."""
    param = EndpointParameter(
        name="resource_id",
        in_="path",
        required=True,
        schema_type="string",
        description="The resource ID"
    )
    assert param.name == "resource_id"
    assert param.in_ == "path"
    assert param.required is True
    assert param.schema_type == "string"


def test_endpoint_response():
    """Test EndpointResponse model."""
    response = EndpointResponse(
        status_code="200",
        description="Successful response",
        schema_type="object"
    )
    assert response.status_code == "200"
    assert response.description == "Successful response"


def test_endpoint_to_openapi_path_item():
    """Test EndpointDefinition.to_openapi_path_item()."""
    endpoint = EndpointDefinition(
        method="GET",
        path="/api/v1/users/{user_id}",
        operation_id="get_user",
        summary="Get user",
        description="Get a user by ID",
        tags=["users"],
        authentication="jwt",
        authorization="rbac",
        path_parameters=[
            EndpointParameter(
                name="user_id",
                in_="path",
                required=True,
                schema_type="integer",
                description="User ID"
            )
        ],
        query_parameters=[],
        responses=[
            EndpointResponse(
                status_code="200",
                description="User retrieved successfully",
                schema_type="object"
            ),
            EndpointResponse(
                status_code="404",
                description="User not found",
                schema_type="object"
            )
        ]
    )

    path_item = endpoint.to_openapi_path_item()
    assert "get" in path_item
    get_operation = path_item["get"]
    assert get_operation["operationId"] == "get_user"
    assert get_operation["summary"] == "Get user"
    assert "parameters" in get_operation
    assert "responses" in get_operation
    # Check that 404 response is included
    assert "404" in get_operation["responses"]


def test_endpoint_design_service():
    """Test EndpointDesignService can be instantiated."""
    service = EndpointDesignService()
    assert service is not None


def test_imports():
    """Test that all endpoint design modules can be imported."""
    from apps.api.app.services.endpoint_design import (
        EndpointDefinition,
        EndpointParameter,
        EndpointResponse,
        EndpointDesignService,
    )
    print("All endpoint design imports successful")
