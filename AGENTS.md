# StaticFlowAI AGENTS.md

## Product Vision
StaticFlowAI is an AI-powered API Engineering, Testing, Security, Deployment and Management Platform. Its primary purpose is to allow users to generate APIs through natural-language prompts. The platform must understand natural-language API requirements, analyze requirements and identify missing information, design API architecture, generate database schemas and migrations, generate backend source code, generate API endpoints and validation, generate OpenAPI documentation, execute functional tests, execute performance and load tests, execute security tests, identify and propose fixes for defects, deploy generated APIs to managed runtimes, provide publicly accessible API URLs, generate and manage API keys, monitor deployed APIs, track API usage, performance and resource consumption, support API versioning and controlled updates, and provide AI-assisted maintenance and optimization. The platform must support arbitrary API domains beyond e-commerce, including fintech, healthcare, SaaS, logistics, education, AI, analytics, social platforms, IoT and custom business applications. The system must distinguish registered users from concurrent users, traffic rates and actual capacity requirements. Architecture and capacity claims must be supported by tests and infrastructure.

## Technology Architecture
- **Monorepo structure** with workspace boundaries between apps, packages, ai, infrastructure, tests and docs
- **Frontend**: Next.js 14 App Router, React, TypeScript, Tailwind CSS, accessible reusable components
- **Backend**: FastAPI, Python 3.11+, SQLAlchemy 2.x, Pydantic 2.x, Alembic for migrations
- **Database**: PostgreSQL 15+ primary, SQLite for isolated tests; SQLAlchemy ORM with soft deletes
- **AI**: Provider-agnostic gateway with NVIDIA Nemotron as default; structured outputs via Pydantic; configurable timeouts, retries, error handling
- **Testing**: Pytest, Vitest, Playwright where appropriate; API integration testing; security testing; performance testing
- **Deployment**: Vercel for Next.js application; Render for FastAPI; managed PostgreSQL; Docker Compose for local development
- **Container**: Docker, Docker Compose; multi-stage builds for production images
- **Security**: Defense-in-depth with RBAC, Argon2id hashing, JWT, rate limiting, input validation, SSRF protection, sandboxed code execution, audit logging

## Directory Ownership
- `apps/web/`: Frontend application and admin interface (Next.js + TypeScript + Tailwind)
- `apps/api/`: Backend control plane (FastAPI + Python + SQLAlchemy + Pydantic)
- `apps/worker/`: Background job processing for API generation, test execution, deployment
- `packages/`: Shared contracts - shared-types, shared-schemas, api-contracts, sf-ir, sdk-generator
- `ai/`: AI engineering system - gateway, providers, models, agents, prompts, workflows, evaluation, guardrails, context
- `infrastructure/`: Docker, deployment configurations, database scripts, monitoring, security, CI
- `tests/`: Platform-wide tests - integration, e2e, security, performance, contract, reliability
- `docs/`: Architecture and implementation documentation
- `scripts/`: Development environment, test execution, linting, formatting, architecture verification

## Coding Standards
- **Frontend**: TypeScript strict mode; ESLint + Prettier; Tailwind CSS v3 with design tokens; Accessible components; Next.js App Router conventions; Component libraries in src/components/ui; Feature modules in src/features; Design tokens in src/styles with colors #090A0B, #111111, #181818, #222222, #E53935, #B91C1C and typography Space Grotesk, Inter, IBM Plex Mono
- **Backend**: Python 3.11+; Pydantic 2.x schemas; SQLAlchemy 2.x ORM; Alembic migrations; FastAPI with structured error responses; Route handlers delegate to services; Repository pattern for data access; Type hints on all public functions; Logging via structlog
- **AI**: Provider-adapter pattern; Structured output validation; Configurable timeouts and exponential-backoff retries; Nemotron as default provider with extensible adapter pattern; Prompt templates with guardrail enforcement; Token usage tracking
- **Git**: Conventional commit messages; Feature branches off main; No force-push; Squash merge on PR; CI must pass before merge; One PR per change; No commits without explicit authorization

## Security Requirements
- **Authentication**: JWT-based for API requests; API key authentication as alternative; Session management with secure, HttpOnly, SameSite cookies
- **RBAC**: Roles superadmin > admin > user > viewer; Organization isolation; Resource-level permissions
- **API Key Security**: Argon2id hashing at rest; Key lifecycle: generate → active → rotated → revoked → deleted; Per-key rate limiting based on subscription tier
- **Input Validation**: Pydantic schema validation for all request bodies; OpenAPI 3.1 schema validation; XSS and SQL injection prevention; File type whitelisting for uploads
- **Rate Limiting**: Global limit 1000 requests/minute; Per-API-key limits based on tier; Burst allowance 10 requests
- **SSRF Protection**: Outgoing request allowlist; DNS rebinding protection; Internal service isolation
- **Sandboxed Code Execution**: Isolated execution environment for generated API user code; Resource limits (CPU, memory, network); No direct infrastructure access; Exit codes enforced
- **Audit Logging**: Immutable event logging; Event types: auth, api_key, admin_action, resource_access, deployment; Retention 90 days minimum; Searchability via Elasticsearch
- **AI Prompt-Injection Defenses**: Input sanitization before prompt construction; Structured prompts only; Output parsing with strict schema enforcement; Configurable timeouts with exponential backoff
- **Dependency Security**: Dependabot for all ecosystems; CVE tracking; Update PRs within 7 days; Lockfiles for reproducibility
- **Production Deployment Controls**: CI/CD pipeline for all deployments; Health checks before traffic routing; Rollback capability; Zero-downtime deploys (blue-green/canary); No direct frontend-to-database connection

## Testing Requirements
- **Pytest**: Unit and integration tests for FastAPI backend; Test discovery at apps/api/tests/; conftest.py for database fixtures
- **Vitest**: Frontend unit tests; React component testing with React Testing Library; Test discovery at apps/web/tests/
- **Contract Tests**: OpenAPI specification validation; Generated from apps/api/app/schemas/
- **Security Tests**: OWASP Top Ten coverage; SQL injection, XSS, CSRF testing; Dependency vulnerability scanning
- **Performance Tests**: Load test structure using locust or k6; Performance baseline expectations documented
- **End-to-End Tests**: Critical user workflows (prompt → generation → deployment); Playwright tests where appropriate
- **Quality Gates**: All tests must pass on PR; Lint and format checks enforced; Type checking (TypeScript strict, Python mypy); No secrets in commits; Coverage thresholds documented

## ECC Usage Requirements
- ECC is integrated into the Kilo Code development environment
- Architecture agent owns repository architecture and module boundaries
- Backend agent owns FastAPI structure and SQLAlchemy model design
- Frontend agent owns Next.js directory structure and design system
- AI engineering agent owns gateway adapter pattern and provider architecture
- Security agent owns threat model and RBAC design
- QA agent owns test strategy and quality gate definitions
- Documentation agent owns architecture and implementation documents
- Use only ECC components accessible by Kilo Code; do not assume Claude Code-specific hooks
- Parallel agents for independent analysis only; never simultaneous modification of same files
- Report unavailable capabilities and continue with verified implementations

## Anti-Hallucination Requirements
- Operate using evidence from the actual repository at /workspaces/staticflowai
- Never invent file paths, line numbers, test results, or command successes
- Verify before acting: print working directory, inspect Git status, branch, remotes
- Inspect existing directories and files before creating duplicates
- Report errors explicitly if a command fails; do not hide errors
- Never fabricate repository information (file paths, line numbers, test results, dependencies)
- Evidence-driven execution: state intended operation, execute, inspect result, verify filesystem, record errors
- No destructive operations: do not delete user files, reset Git history, force-push, remove branches
- If existing file conflicts with target structure, document conflict and preserve it
- All architecture claims must match actual created filesystem; report UNVERIFIED if cannot confirm

## Git Safety Requirements
- Verify repository root before any operation
- Inspect Git status, current branch, and configured remotes before making changes
- Preserve existing work; do not delete, reset, or force-push
- Stage only intended files; use git add <file> selectively
- Write concise commit messages matching repo style
- Before committing, inspect git status, git diff, and git log --oneline -10
- Do not update git config, skip hooks, use interactive -i, or force-push
- Create only when explicitly authorized; otherwise, keep changes as uncommitted untracked files
- Use `gh` for GitHub tasks including PRs, issues, checks, and releases

## Definition of Done
- All required directories exist for the module
- Required foundation files exist with meaningful initial structure
- No accidental duplicate architecture (e.g., two services layers)
- Configuration files are syntactically valid (Python ast parse, JSON/YAML validation)
- Next.js foundation can build if initialized (npm install + next dev)
- FastAPI foundation can import if initialized (python -c "import app.main")
- No secrets introduced in new files (.env files gitignored, no hardcoded keys)
- Git changes understood (modified, new, untracked files documented)
- Architecture documentation matches created filesystem
- Feature catalog modules marked PLANNED or SCAFFOLDED, never IMPLEMENTED without code
- Admin authorization enforced server-side; never client-side editable metadata
- CMS content eventually database-backed; no rebuild required for content edits
- Design system tokens documented and referenced in frontend config
- AI gateway provider-agnostic; Nemotron not hardcoded beyond adapter pattern
- Generated API runtime isolation architecture documented; not yet implemented

## Documentation Requirements
- FEATURE_CATALOG.md: All 20 SF modules with identifier, name, responsibility, main modules, dependencies, status (PLANNED/SCAFFOLDED/NOT_IMPLEMENTED)
- SYSTEM_ARCHITECTURE.md: Monorepo boundaries, data flow, technology stack, deployment architecture
- PRODUCT_REQUIREMENTS.md: 20 core product modules with success metrics
- SECURITY_ARCHITECTURE.md: Defense-in-depth, authentication, RBAC, API key security, input validation
- API_ARCHITECTURE.md: RESTful conventions, versioning strategy, response format, endpoint groups
- DATABASE_ARCHITECTURE.md: Entity models, migration strategy, PostgreSQL specifics, SQLite considerations
- AI_ARCHITECTURE.md: Provider-agnostic gateway, structured outputs, prompt management, token management
- FRONTEND_ARCHITECTURE.md: Next.js App Router, design system tokens, component library, accessibility
- DEPLOYMENT_ARCHITECTURE.md: Vercel + Render targets, Docker strategy, CI/CD pipeline, monitoring
- DEVELOPMENT_ROADMAP.md: Phase gates, milestones, version 0.1.0 goals
- Admin and CMS architecture documentation with authorization boundaries
- Design system documentation with colors, typography, and design principles
- All documentation must match the created filesystem; report discrepancies as UNVERIFIED