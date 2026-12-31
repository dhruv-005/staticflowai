"""StaticFlowAI AI Provider Monitoring"""
import threading

import time
from typing import Dict, Any, Optional, List
from infrastructure.monitoring.config import monitoring_settings
from infrastructure.monitoring.metrics import (
    counter,
    histogram,
    MetricRegistry,
)
from infrastructure.monitoring.logging import get_structured_logger, info
from ai.gateway.gateway import default_gateway


# ─── AI Provider Metric Registries ─────────────────────────────────────

_ai_metric_registries: Dict[str, MetricRegistry] = {}
_ai_metrics_lock = threading.Lock()


def _get_ai_registry(provider_id: str) -> MetricRegistry:
    """Get or create a metric registry for an AI provider."""
    with _ai_metrics_lock:
        if provider_id not in _ai_metric_registries:
            _ai_metric_registries[provider_id] = MetricRegistry()
        return _ai_metric_registries[provider_id]


# ─── AI Monitoring ─────────────────────────────────────────────────────

class AIProviderMonitor:
    """Monitors AI provider request metrics and performance."""

    def __init__(self, provider_id: str):
        self.provider_id = provider_id
        self._registry = _get_ai_registry(provider_id)
        self._logger = get_structured_logger()
        self._lock = threading.Lock()

    def request_started(self, model: str, timeout: float = None) -> None:
        """Called when an AI provider request starts."""
        info(
            f"AI provider request started: {self.provider_id}/{model}",
            component="monitoring.ai",
            provider_id=self.provider_id,
            model=model,
            timeout_seconds=timeout,
        )

        if monitoring_settings.ai_provider_monitoring_enabled:
            registry = _get_ai_registry(self.provider_id)

            # Increment request counter
            registry.counter(
                "ai_provider_requests_total",
                "Total AI provider requests",
                labels=["provider", "model"],
            ).increment(
                1,
                label_values={"provider": self.provider_id, "model": model},
            )

            # Record latency histogram start time
            registry.histogram(
                "ai_provider_request_duration_seconds",
                "AI provider request duration in seconds",
                labels=["provider", "model"],
            )._start_observation(
                label_values={"provider": self.provider_id, "model": model}
            )

    def request_completed(self, model: str, duration: float, success: bool = True) -> None:
        """Called when an AI provider request completes."""
        status = "success" if success else "failure"

        info(
            f"AI provider request completed: {self.provider_id}/{model} ({status})",
            component="monitoring.ai",
            provider_id=self.provider_id,
            model=model,
            duration_seconds=round(duration, 4),
            status=status,
        )

        if monitoring_settings.ai_provider_monitoring_enabled:
            registry = _get_ai_registry(self.provider_id)

            # Record latency
            registry.histogram(
                "ai_provider_request_duration_seconds",
                "AI provider request duration in seconds",
                labels=["provider", "model"],
            ).observe(
                duration,
                label_values={"provider": self.provider_id, "model": model},
            )

            # Increment success/failure counter
            registry.counter(
                "ai_provider_requests_total",
                "Total AI provider requests",
                labels=["provider", "model"],
            ).increment(
                1,
                label_values={"provider": self.provider_id, "model": model},
            )

    def request_failed(self, model: str, duration: float, error: str) -> None:
        """Called when an AI provider request fails."""
        info(
            f"AI provider request failed: {self.provider_id}/{model} ({error})",
            component="monitoring.ai",
            provider_id=self.provider_id,
            model=model,
            duration_seconds=round(duration, 4),
            error=error,
        )

        if monitoring_settings.ai_provider_monitoring_enabled:
            registry = _get_ai_registry(self.provider_id)

            # Record latency even on failure
            registry.histogram(
                "ai_provider_request_duration_seconds",
                "AI provider request duration in seconds",
                labels=["provider", "model"],
            ).observe(
                duration,
                label_values={"provider": self.provider_id, "model": model},
            )

            # Increment failure counter
            registry.counter(
                "ai_provider_requests_total",
                "Total AI provider requests",
                labels=["provider", "model"],
            ).increment(
                1,
                label_values={"provider": self.provider_id, "model": model},
            )

    def get_metrics(self) -> Dict[str, Any]:
        """Get AI provider metrics."""
        with _ai_metrics_lock:
            registry = _ai_metric_registries.get(self.provider_id)
            if registry:
                # Get counter values
                total_requests = registry.counter(
                    "ai_provider_requests_total",
                    "Total AI provider requests",
                    labels=["provider", "model"],
                ).value()

                # Get histogram values
                duration_hist = registry.histogram(
                    "ai_provider_request_duration_seconds",
                    "AI provider request duration in seconds",
                    labels=["provider", "model"],
                )

                return {
                    "provider_id": self.provider_id,
                    "total_requests": total_requests,
                    "duration_histogram": duration_hist.formatted_value()
                    if duration_hist
                    else "no data",
                }

        return {"provider_id": self.provider_id, "total_requests": 0, "duration_histogram": "no data"}


# Default AI provider monitors
_default_ai_monitors: Dict[str, AIProviderMonitor] = {}


def get_ai_monitor(provider_id: str) -> AIProviderMonitor:
    """Get the AI provider monitor for the given provider."""
    global _default_ai_monitors
    if provider_id not in _default_ai_monitors:
        _default_ai_monitors[provider_id] = AIProviderMonitor(provider_id)
    return _default_ai_monitors[provider_id]


def record_request_started(provider_id: str, model: str, timeout: float = None) -> None:
    """Record that an AI provider request has started."""
    get_ai_monitor(provider_id).request_started(model, timeout)


def record_request_completed(provider_id: str, model: str, duration: float, success: bool = True) -> None:
    """Record that an AI provider request has completed."""
    get_ai_monitor(provider_id).request_completed(model, duration, success)


def record_request_failed(provider_id: str, model: str, duration: float, error: str) -> None:
    """Record that an AI provider request has failed."""
    get_ai_monitor(provider_id).request_failed(model, duration, error)


def get_ai_metrics(provider_id: str) -> Dict[str, Any]:
    """Get AI provider metrics."""
    return get_ai_monitor(provider_id).get_metrics()


# Convenience functions for gateway integration
def on_ai_request_started(provider_id: str, model: str, timeout: float = None) -> None:
    """Gateway hook: called when an AI request starts."""
    record_request_started(provider_id, model, timeout)

def on_ai_request_completed(provider_id: str, model: str, duration: float, success: bool = True) -> None:
    """Gateway hook: called when an AI request completes."""
    record_request_completed(provider_id, model, duration, success)

def on_ai_request_failed(provider_id: str, model: str, duration: float, error: str) -> None:
    """Gateway hook: called when an AI request fails."""
    record_request_failed(provider_id, model, duration, error)