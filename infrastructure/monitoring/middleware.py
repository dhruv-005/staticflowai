"""StaticFlowAI Request Monitoring Middleware"""
import threading

from typing import Optional, Dict, Any, Callable
from time import perf_counter
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from infrastructure.monitoring.config import monitoring_settings
from infrastructure.monitoring.logging import (
    get_structured_logger,
    info,
    error,
    set_correlation_id,
    clear_correlation_id,
)
from infrastructure.monitoring.metrics import (
    counter,
    get_metric,
    MetricRegistry,
)


# ─── Metric Registries ─────────────────────────────────────────────────

# Request-level metric registries
_request_metrics: Dict[str, MetricRegistry] = {}
_metrics_lock = threading.Lock()


def _get_request_registry(request_id: str) -> MetricRegistry:
    """Get or create a metric registry for a request."""
    with _metrics_lock:
        if request_id not in _request_metrics:
            _request_metrics[request_id] = MetricRegistry()
        return _request_metrics[request_id]


# ─── Middleware ────────────────────────────────────────────────────────

class MonitoringMiddleware(BaseHTTPMiddleware):
    """FastAPI middleware for request monitoring and metrics collection."""

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        """Process the request with monitoring."""
        # Generate request ID
        request_id = f"{monitoring_settings.service_name}-{int(time.time()*1000)}"

        # Set correlation ID for logging
        set_correlation_id(request_id)

        # Start timing
        start_time = perf_counter()

        # Initialize request metrics registry
        registry = _get_request_registry(request_id)

        # Track request method and path
        path = request.url.path
        if monitoring_settings.request_monitoring_enabled:
            # Record request start
            method_counter = counter(
                "http_requests_total",
                "Total HTTP requests",
                labels=["method", "path", "status"],
            )
            # We'll increment this after the response

        try:
            response: Response = await call_next(request)

            # Calculate duration
            duration = perf_counter() - start_time

            # Get or create response status label
            status_label = str(response.status_code)

            # Increment request counter
            if monitoring_settings.request_monitoring_enabled:
                registry = _get_request_registry(request_id)
                registry.counter(
                    "http_requests_total",
                    "Total HTTP requests",
                    labels=["method", "path", "status"],
                ).increment(
                    1,
                    label_values={
                        "method": request.method,
                        "path": path,
                        "status": status_label,
                    },
                )

                # Record request latency histogram
                if monitoring_settings.metrics_enabled:
                    registry = _get_request_registry(request_id)
                    registry.histogram(
                        "http_request_duration_seconds",
                        "HTTP request duration in seconds",
                        labels=["method", "path"],
                    ).observe(
                        duration,
                        label_values={"method": request.method, "path": path},
                    )

            # Log the request
            logger = get_structured_logger()
            logger.info(
                "HTTP request completed",
                component="monitoring.middleware",
                method=request.method,
                path=path,
                status=response.status_code,
                duration_seconds=round(duration, 4),
                correlation_id=request_id,
            )

            # Add monitoring headers if enabled
            if monitoring_settings.request_monitoring_enabled:
                # Add X-Request-Id header
                pass  # Header already set by FastAPI

            return response

        except Exception as e:
            # Log the error
            logger = get_structured_logger()
            logger.error(
                "HTTP request failed",
                component="monitoring.middleware",
                method=request.method,
                path=path,
                error=str(e),
                correlation_id=request_id,
                exc_info=True,
            )

            # Re-raise
            raise

        finally:
            # Clean up after request
            with _metrics_lock:
                _request_metrics.pop(request_id, None)
            clear_correlation_id()


# ─── Convenience Function ──────────────────────────────────────────────

def add_middleware(app) -> None:
    """Add monitoring middleware to a FastAPI application."""
    if monitoring_settings.request_monitoring_enabled:
        app.add_middleware(MonitoringMiddleware)