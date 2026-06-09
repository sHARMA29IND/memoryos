from prometheus_client import Counter, Histogram, Gauge

# Memory operations
memory_stored_total = Counter(
    "memoryos_memory_stored_total", "Total memories stored", ["memory_type", "source"]
)
memory_retrieved_total = Counter(
    "memoryos_memory_retrieved_total", "Total retrieval requests", ["strategy"]
)
retrieval_latency_seconds = Histogram(
    "memoryos_retrieval_latency_seconds",
    "Retrieval latency in seconds",
    ["strategy"],
    buckets=[0.01, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0],
)
active_memories_gauge = Gauge(
    "memoryos_active_memories", "Current active memory count", ["org_id"]
)
ingestion_errors_total = Counter(
    "memoryos_ingestion_errors_total", "Ingestion errors", ["error_type"]
)
