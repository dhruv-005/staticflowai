"""StaticFlowAI Backend Tests - Application Startup"""

import pytest
import sys
from fastapi import FastAPI

sys.path.insert(0, '/workspaces/staticflowai/apps/api')


def test_app_import():
    """Test that the FastAPI application can be imported."""
    from apps.api.app.main import app
    assert app is not None
    assert app.title == "StaticFlowAI API"
    assert app.version == "0.1.0"


def test_app_routes():
    """Test that the application has the expected routes."""
    from apps.api.app.main import app
    route_paths = {route.path for route in app.routes if hasattr(route, 'path')}
    expected_paths = {'/api/health', '/api/ready', '/api/v1/status'}
    assert expected_paths.issubset(route_paths), f"Missing routes: {expected_paths - route_paths}"