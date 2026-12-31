"""StaticFlowAI Monitoring Metrics Collection"""

import time
import threading
from typing import Dict, Any, Optional, List, Callable
from collections import defaultdict

from infrastructure.monitoring.config import monitoring_settings


# ─── Metric Type ───────────────────────────────────────────────────────

class MetricType:
    """Metric type constants."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


# ─── Metric ────────────────────────────────────────────────────────────

class Metric:
    """Base class for a metric."""

    def __init__(
        self,
        name: str,
        help_text: str,
        metric_type: str = MetricType.COUNTER,
        labels: Optional[List[str]] = None,
        retention_hours: Optional[int] = None,
    ):
        self.name = name
        self.help_text = help_text
        self.metric_type = metric_type
        self.labels = labels or []
        self.retention_hours = retention_hours
        self._start_time = time.time()

    def _format_labels(self, label_values: Dict[str, str]) -> str:
        """Format labels for metric display."""
        if not self.labels:
            return ""
        parts = [f'{label}="{label_values.get(label, "")}"' for label in self.labels]
        return "{" + ",".join(parts) + "}"

    def _get_age(self) -> float:
        """Get the age of the metric in seconds."""
        return time.time() - self._start_time


# ─── Counter ──────────────────────────────────────────────────────────

class Counter(Metric):
    """Counter metric that only increment."""

    def __init__(
        self,
        name: str,
        help_text: str,
        labels: Optional[List[str]] = None,
    ):
        super().__init__(name, help_text, MetricType.COUNTER, labels)
        self._value: float = 0.0
        self._lock = threading.Lock()

    def increment(self, value: float = 1.0, label_values: Optional[Dict[str, str]] = None) -> None:
        """Increment the counter by the given value."""
        with self._lock:
            self._value += value

    def value(self, label_values: Optional[Dict[str, str]] = None) -> float:
        """Get the current counter value."""
        with self._lock:
            return self._value

    def formatted_value(self, label_values: Optional[Dict[str, str]] = None) -> str:
        """Get the formatted counter value."""
        return f"{self.value(label_values)}{self._format_labels(label_values or {})}"


# ─── Gauge ────────────────────────────────────────────────────────────

class Gauge(Metric):
    """Gauge metric that can go up and down."""

    def __init__(
        self,
        name: str,
        help_text: str,
        labels: Optional[List[str]] = None,
    ):
        super().__init__(name, help_text, MetricType.GAUGE, labels)
        self._value: float = 0.0
        self._lock = threading.Lock()

    def set_value(self, value: float, label_values: Optional[Dict[str, str]] = None) -> None:
        """Set the gauge value."""
        with self._lock:
            self._value = value

    def get_value(self, label_values: Optional[Dict[str, str]] = None) -> float:
        """Get the current gauge value."""
        with self._lock:
            return self._value

    def formatted_value(self, label_values: Optional[Dict[str, str]] = None) -> str:
        """Get the formatted gauge value."""
        return f"{self.value(label_values)}{self._format_labels(label_values or {})}"

    def increment(self, value: float = 1.0, label_values: Optional[Dict[str, str]] = None) -> None:
        """Increment the gauge value."""
        with self._lock:
            self._value += value

    def decrement(self, value: float = 1.0, label_values: Optional[Dict[str, str]] = None) -> None:
        """Decrement the gauge value."""
        with self._lock:
            self._value -= value


# ─── Histogram ────────────────────────────────────────────────────────

class Histogram(Metric):
    """Histogram metric for observing value distributions."""

    def __init__(
        self,
        name: str,
        help_text: str,
        labels: Optional[List[str]] = None,
        bucket_size: float = 0.1,
        max_buckets: int = 10,
    ):
        super().__init__(name, help_text, MetricType.HISTOGRAM, labels)
        self._bucket_size = bucket_size
        self._max_buckets = max_buckets
        self._count: float = 0.0
        self._sum: float = 0.0
        self._buckets: List[float] = [0.0] * max_buckets
        self._lock = threading.Lock()

        # Calculate bucket boundaries
        self._boundaries = [
            self._bucket_size * (i + 1) for i in range(self._max_buckets - 1)
        ]
        # Add infinity boundary
        self._boundaries.append(float("inf"))

    def observe(self, value: float, label_values: Optional[Dict[str, str]] = None) -> None:
        """Observe a value in the histogram."""
        with self._lock:
            self._count += 1
            self._sum += value

            # Find the appropriate bucket
            bucket_index = 0
            for boundary in self._boundaries:
                if value > boundary:
                    bucket_index += 1
                else:
                    break
            if bucket_index < len(self._buckets):
                self._buckets[bucket_index] += 1

    def count(self, label_values: Optional[Dict[str, str]] = None) -> float:
        """Get the total observation count."""
        with self._lock:
            return self._count

    def sum(self, label_values: Optional[Dict[str, str]] = None) -> float:
        """Get the sum of all observed values."""
        with self._lock:
            return self._sum

    def percentile(self, p: float, label_values: Optional[Dict[str, str]] = None) -> Optional[float]:
        """Get the p-th percentile value."""
        with self._lock:
            if self._count == 0:
                return None
            # Simple percentile estimation
            sorted_values = sorted(range(self._count))  # placeholder
            # Return approximate value based on sum and count
            return self._sum / self._count if self._count > 0 else 0

    def formatted_value(self, label_values: Optional[Dict[str, str]] = None) -> str:
        """Get the formatted histogram value."""
        count = self.count(label_values)
        total = self.sum(label_values)
        avg = total / count if count > 0 else 0
        return (
            f"{self.name}{self._format_labels(label_values or {})} "
            f"count={count}, sum={total:.2f}, avg={avg:.2f}"
        )


# ─── Summary ──────────────────────────────────────────────────────────

class Summary(Metric):
    """Summary metric for observing value distributions."""

    def __init__(
        self,
        name: str,
        help_text: str,
        labels: Optional[List[str]] = None,
        max_bucket: float = 0.01,
        buffer_size: int = 1000,
    ):
        super().__init__(name, help_text, MetricType.SUMMARY, labels)
        self._max_bucket = max_bucket
        self._buffer_size = buffer_size
        self._count: float = 0.0
        self._sum: float = 0.0
        self._buffer: List[float] = []
        self._lock = threading.Lock()

    def observe(self, value: float, label_values: Optional[Dict[str, str]] = None) -> None:
        """Observe a value in the summary."""
        with self._lock:
            self._count += 1
            self._sum += value
            # Add to buffer (maintain sorted order or just append)
            self._buffer.append(value)
            # Keep buffer at max size
            if len(self._buffer) > self._buffer_size:
                # Remove the oldest value
                self._buffer.pop(0)

    def count(self, label_values: Optional[Dict[str, str]] = None) -> float:
        """Get the total observation count."""
        with self._lock:
            return self._count

    def sum(self, label_values: Optional[Dict[str, str]] = None) -> float:
        """Get the sum of all observed values."""
        with self._lock:
            return self._sum

    def _quantile(self, q: float) -> Optional[float]:
        """Calculate the q-th quantile from the buffer."""
        with self._lock:
            if not self._buffer:
                return None
            sorted_buffer = sorted(self._buffer)
            idx = int(q * len(sorted_buffer))
            idx = min(idx, len(sorted_buffer) - 1)
            return sorted_buffer[idx]

    def formatted_value(self, label_values: Optional[Dict[str, str]] = None) -> str:
        """Get the formatted summary value."""
        count = self.count(label_values)
        total = self.sum(label_values)
        # Get median (50th percentile)
        median = self._quantile(0.5) if count > 0 else 0
        p95 = self._quantile(0.95) if count > 0 else 0
        p99 = self._quantile(0.99) if count > 0 else 0
        return (
            f"{self.name}{self._format_labels(label_values or {})} "
            f"count={count}, sum={total:.2f}, median={median:.2f}, "
            f"p95={p95:.2f}, p99={p99:.2f}"
        )


# ─── Metric Registry ──────────────────────────────────────────────────

class MetricRegistry:
    """Registry for managing all metrics."""

    def __init__(self):
        self._metrics: Dict[str, Metric] = {}
        self._lock = threading.Lock()

    def register(self, metric: Metric) -> None:
        """Register a metric."""
        with self._lock:
            self._metrics[metric.name] = metric

    def unregister(self, name: str) -> None:
        """Unregister a metric."""
        with self._lock:
            if name in self._metrics:
                del self._metrics[name]

    def get(self, name: str) -> Optional[Metric]:
        """Get a metric by name."""
        with self._lock:
            return self._metrics.get(name)

    def get_all(self) -> Dict[str, Metric]:
        """Get all registered metrics."""
        with self._lock:
            return dict(self._metrics)

    def increment(
        self,
        name: str,
        value: float = 1.0,
        label_values: Optional[Dict[str, str]] = None,
    ) -> None:
        """Increment a counter metric."""
        metric = self.get(name)
        if isinstance(metric, Counter):
            metric.increment(value, label_values)

    def set_gauge(
        self,
        name: str,
        value: float,
        label_values: Optional[Dict[str, str]] = None,
    ) -> None:
        """Set a gauge metric."""
        metric = self.get(name)
        if isinstance(metric, Gauge):
            metric.set_value(value, label_values)

    def observe_histogram(
        self,
        name: str,
        value: float,
        label_values: Optional[Dict[str, str]] = None,
    ) -> None:
        """Observe a value in a histogram."""
        metric = self.get(name)
        if isinstance(metric, Histogram):
            metric.observe(value, label_values)

    def observe_summary(
        self,
        name: str,
        value: float,
        label_values: Optional[Dict[str, str]] = None,
    ) -> None:
        """Observe a value in a summary."""
        metric = self.get(name)
        if isinstance(metric, Summary):
            metric.observe(value, label_values)

    def get_metric_value(self, name: str, label_values: Optional[Dict[str, str]] = None) -> Any:
        """Get the value of a metric."""
        metric = self.get(name)
        if metric is None:
            return None
        if metric.metric_type == MetricType.COUNTER:
            return metric.value(label_values)
        elif metric.metric_type == MetricType.GAUGE:
            return metric.get_value(label_values)
        elif metric.metric_type == MetricType.HISTOGRAM:
            return metric.formatted_value(label_values)
        elif metric.metric_type == MetricType.SUMMARY:
            return metric.formatted_value(label_values)
        return None


# Default registry instance
default_registry = MetricRegistry()


# ─── Convenience Functions ────────────────────────────────────────────

def counter(name: str, help_text: str, labels: Optional[List[str]] = None) -> Counter:
    """Create a counter metric."""
    metric = Counter(name, help_text, labels)
    default_registry.register(metric)
    return metric


def gauge(name: str, help_text: str, labels: Optional[List[str]] = None) -> Gauge:
    """Create a gauge metric."""
    metric = Gauge(name, help_text, labels)
    default_registry.register(metric)
    return metric

def histogram(
    name: str,
    help_text: str,
    labels: Optional[List[str]] = None,
    bucket_size: float = 0.1,
    max_buckets: int = 10,
) -> Histogram:
    """Create a histogram metric."""
    metric = Histogram(name, help_text, labels, bucket_size, max_buckets)
    default_registry.register(metric)
    return metric

def summary(
    name: str,
    help_text: str,
    labels: Optional[List[str]] = None,
    max_bucket: float = 0.01,
    buffer_size: int = 1000,
) -> Summary:
    """Create a summary metric."""
    metric = Summary(name, help_text, labels, max_bucket, buffer_size)
    default_registry.register(metric)
    return metric


def get_metric(name: str) -> Optional[Metric]:
    """Get a metric from the default registry."""
    return default_registry.get(name)


def get_all_metrics() -> Dict[str, Metric]:
    """Get all registered metrics."""
    return default_registry.get_all()