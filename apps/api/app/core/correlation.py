"""StaticFlowAI Request Correlation Middleware"""

import time
import uuid
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.types import ASGIApp, Scope, Receive, Send

from app.core.logging import get_logger

logger = get_logger(__name__)


class CorrelationMiddleware(BaseHTTPMiddleware):
    """Add correlation ID to each request and log with context."""

    async def dispatch(self, app: ASGIApp, scope: Scope, receive: Receive, send: Send) -> None:
        # Generate or extract correlation ID
        correlation_id = scope.get("correlation_id", None)
        if correlation_id is None:
            correlation_id = str(uuid.uuid4())

        # Store in scope for downstream use
        scope["correlation_id"] = correlation_id

        # Add correlation ID to response headers
        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                headers = message.get("headers", [])
                headers.append((b"x-correlation-id", correlation_id.encode()))
                message["headers"] = headers
            await send(message)

        start_time = time.time()

        async def receive_wrapper():
            return await receive()

        # Process the request
        await app(scope, receive_wrapper, send_wrapper)

        # Log request completion
        process_time = time.time() - start_time
        logger.info(
            "Request completed",
            extra={
                "correlation_id": correlation_id,
                "method": scope.get("method", "UNKNOWN"),
                "path": scope.get("path", "/"),
                "process_time_ms": round(process_time * 1000, 2),
            },
        )