"""StaticFlowAI Requirement Analysis Unit Tests"""

import sys
sys.path.insert(0, '/workspaces/staticflowai/apps/api')

from pydantic import ValidationError

from apps.api.app.services.requirement_analysis import (
    FunctionalRequirement,
    NonFunctionalRequirement,
    APIResource,
    Relationship,
    SecurityRequirement,
    Ambiguity,
    AnalysisResult,
)


def test_functional_requirement():
    """Test FunctionalRequirement model."""
    fr = FunctionalRequirement(name="User Registration", description="Users can register")
    assert fr.name == "User Registration"
    assert fr.description == "Users can register"
    assert fr.category == "general"


def test_non_functional_requirement():
    """Test NonFunctionalRequirement model."""
    nfr = NonFunctionalRequirement(name="Performance", description="Fast response", priority="high")
    assert nfr.name == "Performance"
    assert nfr.priority == "high"


def test_api_resource():
    """Test APIResource model."""
    resource = APIResource(name="User", description="API user", data_type="object")
    assert resource.name == "User"
    assert resource.data_type == "object"


def test_relationship():
    """Test Relationship model."""
    rel = Relationship(type="one-to-many", from_resource="User", to_resource="Order")
    assert rel.type == "one-to-many"
    assert rel.from_resource == "User"
    assert rel.to_resource == "Order"


def test_security_requirement():
    """Test SecurityRequirement model."""
    sec = SecurityRequirement(
        auth_method="jwt",
        authorization_rules=["admin_required"],
        role_definitions=["admin", "user"],
        sensitive_data=["password", "ssn"]
    )
    assert sec.auth_method == "jwt"
    assert "admin_required" in sec.authorization_rules
    assert "password" in sec.sensitive_data


def test_ambiguity():
    """Test Ambiguity model."""
    amb = Ambiguity(
        question="What auth method?",
        category="security",
        priority="high"
    )
    assert amb.question == "What auth method?"
    assert amb.category == "security"
    assert amb.priority == "high"


def test_analysis_result():
    """Test AnalysisResult model."""
    func_reqs = [FunctionalRequirement(name="User Registration", description="Users can register")]
    nf_reqs = [NonFunctionalRequirement(name="Performance", description="Fast response", priority="high")]
    resources = [APIResource(name="User", description="API user")]
    relationships = [Relationship(type="one-to-many", from_resource="User", to_resource="Order")]
    security = SecurityRequirement(auth_method="jwt", role_definitions=["admin"])
    ambiguities = [Ambiguity(question="Pagination?", category="data-management", priority="medium")]

    result = AnalysisResult(
        functional_requirements=func_reqs,
        non_functional_requirements=nf_reqs,
        api_resources=resources,
        relationships=relationships,
        security_requirements=security,
        ambiguities=ambiguities,
        missing_decisions=["pagination strategy"],
        assumptions=["Using JWT auth"],
        risks=["Potential data exposure"],
        suggested_architecture="micro-services"
    )

    assert len(result.functional_requirements) == 1
    assert len(result.non_functional_requirements) == 1
    assert len(result.api_resources) == 1
    assert len(result.relationships) == 1
    assert result.security_requirements.auth_method == "jwt"
    assert len(result.ambiguities) == 1
    assert "pagination strategy" in result.missing_decisions
    assert "Using JWT auth" in result.assumptions
    assert "Potential data exposure" in result.risks
    assert result.suggested_architecture == "micro-services"


def test_imports():
    """Test that all requirement analysis modules can be imported."""
    from apps.api.app.services.requirement_analysis import (
        FunctionalRequirement, NonFunctionalRequirement,
        APIResource, Relationship, SecurityRequirement,
        Ambiguity, AnalysisResult
    )
    print("All requirement analysis imports successful")
