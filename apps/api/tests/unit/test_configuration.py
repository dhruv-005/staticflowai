"""StaticFlowAI Backend Tests - Configuration Validation"""

import pytest
import sys
from pydantic import ValidationError

sys.path.insert(0, '/workspaces/staticflowai/apps/api')


def test_settings_import():
    """Test that settings can be imported and have expected defaults."""
    from apps.api.app.core.configuration import settings
    assert settings is not None
    assert settings.app_name == "StaticFlowAI API"
    assert settings.environment in ("development", "production")
    assert settings.api_version == "v1"


def test_settings_database_url():
    """Test that settings have a database URL configured."""
    from apps.api.app.core.configuration import settings
    assert settings.database_url is not None
    assert "postgresql" in settings.database_url or "sqlite" in settings.database_url


def test_settings_cors_origins():
    """Test that settings have CORS origins configured."""
    from apps.api.app.core.configuration import settings
    assert settings.cors_origins is not None
    assert len(settings.cors_origins) > 0