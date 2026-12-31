"""StaticFlowAI Backend Tests - Database Models"""

import pytest
import sys
from sqlalchemy import inspect

sys.path.insert(0, '/workspaces/staticflowai/apps/api')
from apps.api.app.models import Base, User, Organization, OrganizationMembership, Project, APIKey, AuditLog


def test_model_metadata():
    """Test that all models are properly registered in metadata."""
    tables = list(Base.metadata.tables.keys())
    expected_tables = {'users', 'organizations', 'organization_memberships', 'projects', 'api_keys', 'audit_logs', 'authentication_sessions', 'generation_requests'}
    assert set(tables) == expected_tables, f"Table mismatch: {set(tables) - expected_tables} vs {expected_tables - set(tables)}"


def test_user_model():
    """Test User model has required columns."""
    user_table = Base.metadata.tables['users']
    columns = {col.name for col in user_table.columns}
    expected = {'id', 'email', 'full_name', 'is_active', 'is_superuser', 'is_verified',
                'password_hash', 'last_login_at', 'created_at', 'updated_at'}
    assert expected.issubset(columns), f"Missing user columns: {expected - columns}"


def test_organization_model():
    """Test Organization model has required columns."""
    org_table = Base.metadata.tables['organizations']
    columns = {col.name for col in org_table.columns}
    expected = {'id', 'name', 'description', 'plan', 'is_active', 'created_at', 'updated_at'}
    assert expected.issubset(columns), f"Missing org columns: {expected - columns}"


def test_organization_membership_model():
    """Test OrganizationMembership model has required columns."""
    mem_table = Base.metadata.tables['organization_memberships']
    columns = {col.name for col in mem_table.columns}
    expected = {'id', 'user_id', 'organization_id', 'role', 'is_active', 'created_at'}
    assert expected.issubset(columns), f"Missing membership columns: {expected - columns}"


def test_project_model():
    """Test Project model has required columns."""
    proj_table = Base.metadata.tables['projects']
    columns = {col.name for col in proj_table.columns}
    expected = {'id', 'name', 'description', 'organization_id', 'is_active', 'created_at', 'updated_at'}
    assert expected.issubset(columns), f"Missing project columns: {expected - columns}"


def test_api_key_model():
    """Test APIKey model has required columns."""
    key_table = Base.metadata.tables['api_keys']
    columns = {col.name for col in key_table.columns}
    expected = {'id', 'key_prefix', 'key_hash', 'name', 'permissions', 'rate_limit',
                'expires_at', 'is_revoked', 'is_active', 'project_id', 'created_at', 'created_by'}
    assert expected.issubset(columns), f"Missing key columns: {expected - columns}"


def test_audit_log_model():
    """Test AuditLog model has required columns."""
    log_table = Base.metadata.tables['audit_logs']
    columns = {col.name for col in log_table.columns}
    expected = {'id', 'event_type', 'actor_id', 'target_id', 'target_type', 'details', 'created_at'}
    assert expected.issubset(columns), f"Missing audit columns: {expected - columns}"