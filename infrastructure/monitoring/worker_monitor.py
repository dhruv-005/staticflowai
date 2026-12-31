"""StaticFlowAI Worker Monitoring"""
import threading

import time
from typing import Dict, Any, Optional, List
from infrastructure.monitoring.config import monitoring_settings
from infrastructure.monitoring.metrics import (
    counter,
    gauge,
    histogram,
    MetricRegistry,
)
from infrastructure.monitoring.logging import get_structured_logger, info
from apps.worker import default_worker, JobType, JobStatus


# ─── Worker Metric Registries ──────────────────────────────────────────

_worker_metric_registries: Dict[str, MetricRegistry] = {}
_worker_metrics_lock = threading.Lock()


def _get_worker_registry(worker_id: str) -> MetricRegistry:
    """Get or create a metric registry for a worker."""
    with _worker_metrics_lock:
        if worker_id not in _worker_metric_registries:
            _worker_metric_registries[worker_id] = MetricRegistry()
        return _worker_metric_registries[worker_id]


# ─── Worker Monitoring ─────────────────────────────────────────────────

class WorkerMonitor:
    """Monitors worker job execution and performance."""

    def __init__(self, worker_id: Optional[str] = None):
        self.worker_id = worker_id or monitoring_settings.service_name
        self._registry = _get_worker_registry(self.worker_id)
        self._logger = get_structured_logger()
        self._lock = threading.Lock()

    def job_started(self, job_type: str, job_id: str) -> None:
        """Called when a job starts executing."""
        info(
            f"Job started: {job_type}/{job_id}",
            component="monitoring.worker",
            job_type=job_type,
            job_id=job_id,
            worker_id=self.worker_id,
        )

        # Increment pending job counter
        if monitoring_settings.worker_monitoring_enabled:
            registry = _get_worker_registry(self.worker_id)
            registry.counter(
                "worker_jobs_pending_total",
                "Total pending worker jobs",
                labels=["job_type"],
            ).increment(
                1,
                label_values={"job_type": job_type},
            )

    def job_completed(self, job_type: str, job_id: str, success: bool = True) -> None:
        """Called when a job completes execution."""
        status = JobStatus.COMPLETED if success else JobStatus.FAILED

        info(
            f"Job {status}: {job_type}/{job_id}",
            component="monitoring.worker",
            job_type=job_type,
            job_id=job_id,
            status=status,
            worker_id=self.worker_id,
        )

        # Decrement pending, increment completed/failed
        if monitoring_settings.worker_monitoring_enabled:
            registry = _get_worker_registry(self.worker_id)

            # Decrement pending
            registry.counter(
                "worker_jobs_pending_total",
                "Total pending worker jobs",
                labels=["job_type"],
            ).increment(
                -1,
                label_values={"job_type": job_type},
            )

            # Increment completed or failed
            status_label = JobStatus.COMPLETED if success else JobStatus.FAILED
            registry.counter(
                "worker_jobs_completed_total"
                if success
                else "worker_jobs_failed_total",
                "Total worker jobs completed/failed",
                labels=["job_type"],
            ).increment(
                1,
                label_values={"job_type": job_type},
            )

    def job_duration(self, job_type: str, job_id: str, duration: float) -> None:
        """Record job execution duration."""
        info(
            f"Job duration: {job_type}/{job_id} = {duration:.2f}s",
            component="monitoring.worker",
            job_type=job_type,
            job_id=job_id,
            duration_seconds=round(duration, 4),
            worker_id=self.worker_id,
        )

        if monitoring_settings.worker_monitoring_enabled:
            registry = _get_worker_registry(self.worker_id)
            registry.histogram(
                "worker_job_duration_seconds",
                "Worker job execution duration in seconds",
                labels=["job_type"],
            ).observe(
                duration,
                label_values={"job_type": job_type},
            )

    def get_stats(self) -> Dict[str, Any]:
        """Get worker monitoring statistics."""
        with _worker_metrics_lock:
            registry = _worker_metric_registries.get(self.worker_id)
            if registry:
                # Get counter values
                pending = registry.counter(
                    "worker_jobs_pending_total",
                    "Total pending worker jobs",
                    labels=["job_type"],
                ).value()
                completed = registry.counter(
                    "worker_jobs_completed_total",
                    "Total worker jobs completed",
                    labels=["job_type"],
                ).value()
                failed = registry.counter(
                    "worker_jobs_failed_total",
                    "Total worker jobs failed",
                    labels=["job_type"],
                ).value()

                # Get histogram values
                duration_hist = registry.histogram(
                    "worker_job_duration_seconds",
                    "Worker job execution duration in seconds",
                    labels=["job_type"],
                )

                return {
                    "worker_id": self.worker_id,
                    "pending_jobs": pending,
                    "completed_jobs": completed,
                    "failed_jobs": failed,
                    "duration_histogram": duration_hist.formatted_value()
                    if duration_hist
                    else "no data",
                }

        return {"worker_id": self.worker_id, "pending_jobs": 0, "completed_jobs": 0, "failed_jobs": 0}


# Default worker monitor instance
default_worker_monitor: Optional[WorkerMonitor] = None


def get_worker_monitor(worker_id: Optional[str] = None) -> WorkerMonitor:
    """Get the default worker monitor instance."""
    global default_worker_monitor
    if default_worker_monitor is None:
        default_worker_monitor = WorkerMonitor(worker_id or monitoring_settings.service_name)
    return default_worker_monitor


def register_job_started(job_type: str, job_id: str) -> None:
    """Record that a job has started."""
    get_worker_monitor().job_started(job_type, job_id)


def register_job_completed(job_type: str, job_id: str, success: bool = True) -> None:
    """Record that a job has completed."""
    get_worker_monitor().job_completed(job_type, job_id, success)


def register_job_duration(job_type: str, job_id: str, duration: float) -> None:
    """Record job execution duration."""
    get_worker_monitor().job_duration(job_type, job_id, duration)


def get_worker_stats() -> Dict[str, Any]:
    """Get worker monitoring statistics."""
    return get_worker_monitor().get_stats()