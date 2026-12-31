"""StaticFlowAI AI Gateway - Prompt Management"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator


# ─── Prompt ──────────────────────────────────────────────────────────

class AIPrompt(BaseModel):
    """AI prompt template."""

    id: Optional[str] = Field(
        default=None,
        description="Prompt identifier",
    )
    name: str = Field(
        default="",
        description="Prompt name",
    )
    version: str = Field(
        default="1.0",
        description="Prompt version",
    )
    template: str = Field(
        default="",
        description="Prompt template",
    )
    description: Optional[str] = Field(
        default=None,
        description="Prompt description",
    )
    category: Optional[str] = Field(
        default="general",
        description="Prompt category",
    )
    created_at: Optional[float] = Field(
        default=None,
        description="Creation timestamp",
    )
    updated_at: Optional[float] = Field(
        default=None,
        description="Last update timestamp",
    )

    @validator("template")
    def validate_template(cls, v: str) -> str:
        """Validate prompt template."""
        if not v:
            raise ValueError("Prompt template cannot be empty")
        return v

    def render(self, **kwargs: Any) -> str:
        """Render the prompt with variables.

        Args:
            **kwargs: Variables to substitute in the template.

        Returns:
            str: Rendered prompt.
        """
        result = self.template
        for key, value in kwargs.items():
            result = result.replace("{{{key}}}", str(value))
        return result

    def render(self, **kwargs: Any) -> str:
        """Render the prompt with variables."""
        return self._render(**kwargs)


# ─── Prompt Registry ───────────────────────────────────────────────

class PromptRegistry:
    """AI prompt registry."""

    def __init__(self):
        self._prompts: Dict[str, AIPrompt] = {}
        self._versions: Dict[str, Dict[str, AIPrompt]] = {}

    def add(self, prompt: AIPrompt) -> None:
        """Add a prompt to the registry."""
        self._prompts[prompt.id] = prompt
        if prompt.version not in self._versions:
            self._versions[prompt.version] = {}
        self._versions[prompt.version][prompt.id] = prompt

    def get(self, prompt_id: str) -> AIPrompt:
        """Get a prompt by identifier."""
        return self._prompts.get(prompt_id)

    def get_by_version(self, version: str) -> Dict[str, AIPrompt]:
        """Get prompts by version."""
        return self._versions.get(version, {})

    def get_all(self) -> Dict[str, AIPrompt]:
        """Get all prompts."""
        return self._prompts

    def get_all_versions(self) -> Dict[str, Dict[str, AIPrompt]]:
        """Get all prompt versions."""
        return self._versions

    def update(self, prompt: AIPrompt) -> None:
        """Update a prompt.

        Args:
            prompt: The prompt to update.
        """
        self._prompts[prompt.id] = prompt
        version = prompt.version
        if version not in self._versions:
            self._versions[version] = {}
        self._versions[version][prompt.id] = prompt

    def delete(self, prompt_id: str) -> None:
        """Delete a prompt.

        Args:
            prompt_id: The prompt identifier to delete.
        """
        if prompt_id in self._prompts:
            del self._prompts[prompt_id]
            for version_dict in self._versions.values():
                if prompt_id in version_dict:
                    del version_dict[prompt_id]


# ─── Prompt Rendering ─────────────────────────────────────────────

def render_prompt(template: str, **kwargs: Any) -> str:
    """Render a prompt template with variables.

    Args:
        template: The prompt template.
        **kwargs: Variables to substitute.

    Returns:
        The rendered prompt.
    """
    result = template
    for key, value in kwargs.items():
        result = result.replace({{{key}}}", str(value))
    return result


# ─── Prompt Template Examples ─────────────────────────────────────

# Example prompt templates
PROMPT_TEMPLATES = {
    "code_generation": """
Generate a {language} {function_type} function.
Requirements:
- Follow best practices
- Include error handling
- Include documentation
- Use {framework} framework

Prompt: {user_prompt}""",

    "code_review": """
Review the following {language} code.
- Check for bugs
- Check for security issues
- Check for performance issues
- Check for code style
- Provide suggestions

Code:
{code}""",

    "summarization": """
Summarize the following text:
{text}

Provide a concise summary focusing on:
- Main points
- Key insights
- Action items""",
PYEOF