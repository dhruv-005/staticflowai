import sys
import sys
sys.path.insert(0, '/workspaces/staticflowai/ai')

# Package variables
__version__ = "0.1.0"

# Package variables
AIRequest = None
AIResponse = None
AIUsage = None
DEFAULT_AI_PROVIDER = "nemotron"
DEFAULT_AI_MODEL = "Nemotron"
DEFAULT_TIMEOUT_SECONDS = 30
DEFAULT_MAX_RETRIES = 3
PROVIDER_NEMOTRON = "nemotron"
PROVIDER_OPENAI = "openai"
PROVIDER_ANTHROPIC = "anthropic"
PROVIDER_ANTHROPIC_CLAUDE_3 = "anthropic-claude-3"

# Convenience imports (to be set after gateway module initialization)
# These are placeholders - actual values set through gateway module initialization
