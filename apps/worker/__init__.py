"""StaticFlowAI Background Worker"""

import uuid
import time
from typing import Optional, List, Dict, Any, Callable
from datetime import datetime, timezone
from pydantic import BaseModel, Field


# ─── Job Types ───────────────────────────────────────────────────────────

class JobType:
    """Background job type constants."""
    API_GENERATION = "api_generation"
    CODE_GENERATION = "code_generation"
    TEST_EXECUTION = "test_execution"
    SECURITY_SCAN = "security_scan"
    DEPLOYMENT = "deployment"
    MONITORING = "monitoring"


# ─── Job Status ──────────────────────────────────────────────────────────

class JobStatus:
    """Background job status constants."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# ─── Job Definition ──────────────────────────────────────────────────────

class JobDefinition(BaseModel):
    """Background job definition."""
    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Job identifier"
    )
    type: str = Field(..., description="Job type")
    payload: Dict[str, Any] = Field(
        default_factory=dict, description="Job payload data"
    )
    status: str = Field(default=JobStatus.PENDING, description="Job status")
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="Creation timestamp ISO 8601"
    )
    started_at: Optional[str] = Field(
        default=None, description="Start timestamp ISO 8601"
    )
    completed_at: Optional[str] = Field(
        default=None, description="Completion timestamp ISO 8601"
    )
    result: Optional[Dict[str, Any]] = Field(
        default=None, description="Job result data"
    )
    error: Optional[str] = Field(
        default=None, description="Error message if failed"
    )
    retry_count: int = Field(default=0, description="Number of retries")
    max_retries: int = Field(default=3, description="Maximum retries")


# ─── Worker ──────────────────────────────────────────────────────────────

class Worker:
    """Background job worker."""

    def __init__(self, worker_id: Optional[str] = None):
        self.worker_id = worker_id or str(uuid.uuid4())
        self.job_handlers: Dict[str, Callable] = {}
        self.jobs: List[JobDefinition] = []
        self.is_running = False

    def register_handler(self, job_type: str, handler: Callable) -> None:
        """Register a handler for a job type."""
        self.job_handlers[job_type] = handler

    def enqueue(self, job: JobDefinition) -> str:
        """Enqueue a job for processing."""
        self.jobs.append(job)
        return job.id

    def get_job(self, job_id: str) -> Optional[JobDefinition]:
        """Get a job by ID."""
        for job in self.jobs:
            if job.id == job_id:
                return job
        return None

    def process_job(self, job: JobDefinition) -> JobDefinition:
        """Process a single job."""
        handler = self.job_handlers.get(job.type)
        if not handler:
            job.status = JobStatus.FAILED
            job.error = f"No handler registered for job type: {job.type}"
            job.completed_at = datetime.now(timezone.utc).isoformat()
            return job

        job.status = JobStatus.RUNNING
        job.started_at = datetime.now(timezone.utc).isoformat()

        try:
            result = handler(job.payload)
            job.status = JobStatus.COMPLETED
            job.result = result if isinstance(result, dict) else {"result": result}
        except Exception as e:
            job.retry_count += 1
            if job.retry_count >= job.max_retries:
                job.status = JobStatus.FAILED
                job.error = str(e)
            else:
                job.status = JobStatus.PENDING
        finally:
            job.completed_at = datetime.now(timezone.utc).isoformat()

        return job

    def process_all(self) -> List[JobDefinition]:
        """Process all pending jobs."""
        results = []
        for job in self.jobs:
            if job.status == JobStatus.PENDING:
                results.append(self.process_job(job))
        return results

    def get_stats(self) -> Dict[str, int]:
        """Get worker statistics."""
        stats = {status: 0 for status in [
            JobStatus.PENDING, JobStatus.RUNNING,
            JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED
        ]}
        for job in self.jobs:
            stats[job.status] = stats.get(job.status, 0) + 1
        return stats


# ─── Default Worker Instance ─────────────────────────────────────────────

default_worker = Worker()


# ─── Export ──────────────────────────────────────────────────────────────

__all__ = [
    "JobType",
    "JobStatus",
    "JobDefinition",
    "Worker",
    "default_worker",
]