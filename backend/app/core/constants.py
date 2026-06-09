from enum import StrEnum


class MemoryType(StrEnum):
    SHORT_TERM = "short_term"
    WORKING = "working"
    SEMANTIC = "semantic"
    EPISODIC = "episodic"
    PROCEDURAL = "procedural"
    ARCHIVED = "archived"


class MemoryStatus(StrEnum):
    ACTIVE = "active"
    DECAYED = "decayed"
    ARCHIVED = "archived"
    DELETED = "deleted"


class IngestionSource(StrEnum):
    CONVERSATION = "conversation"
    FILE = "file"
    AGENT_OUTPUT = "agent_output"
    API_EVENT = "api_event"
    USER_METADATA = "user_metadata"
    WORKFLOW = "workflow"
    TOOL_USAGE = "tool_usage"


class RetrievalStrategy(StrEnum):
    SEMANTIC = "semantic"
    TEMPORAL = "temporal"
    GRAPH = "graph"
    HYBRID = "hybrid"
    TASK_AWARE = "task_aware"


class LLMProvider(StrEnum):
    OLLAMA = "ollama"
    OPENAI = "openai"
    VLLM = "vllm"
    LM_STUDIO = "lm_studio"
    CUSTOM = "custom"


QDRANT_COLLECTION = "memories"
MEMORY_GRAPH_LABEL = "Memory"
ENTITY_GRAPH_LABEL = "Entity"
CONCEPT_GRAPH_LABEL = "Concept"
