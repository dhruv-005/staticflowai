"""StaticFlowAI FastAPI Application Factory"""

import uuid

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from contextlib import asynccontextmanager

from app.core.configuration import settings
from app.core.logging import setup_logging
from app.core.exceptions import register_exception_handlers
from app.core.correlation import CorrelationMiddleware

from app.api.v1 import v1_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting StaticFlowAI API", extra={"service": "staticflowai-api"})
    yield
    # Shutdown
    logger.shutdown()


# Create logger after import
from app.core.logging import get_logger
logger = get_logger(__name__)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="StaticFlowAI API",
        description="AI-powered API Engineering, Testing, Security, Deployment and Management Platform",
        version="0.1.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )

    # Configure structured logging
    setup_logging()

    # Correlation ID middleware
    app.add_middleware(CorrelationMiddleware)

    # CORS configuration with explicit origins
    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
            allow_headers=["*"],
        )
    else:
        # Development default - restrict in production
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
            allow_headers=["*"],
        )

    # Register exception handlers
    register_exception_handlers(app)

    # Include versioned API routes
    app.include_router(v1_router, prefix=settings.api_v1_str, tags=["v1"])

    # Global routes
    @app.get("/api/health", tags=["health"])
    async def health_check():
        """Health check endpoint."""
        return {"status": "ok", "service": "staticflowai-api"}

    @app.get("/api/ready", tags=["health"], include_in_schema=False)
    async def readiness_check():
        """Readiness endpoint - verifies database connectivity."""
        from app.database import get_db
        try:
            db = next(get_db())
            return {"status": "ready", "database": "connected"}
        except Exception:
            return JSONResponse(
                status_code=503,
                content={"status": "not ready", "detail": "database unavailable"},
            )

    @app.get("/api/v1/status", tags=["v1"], include_in_schema=False)
    async def api_status():
        """API v1 status (internal use)."""
        return {"version": "v1.0.0"}

    return app


# Create app instance for convenience
app = create_app()