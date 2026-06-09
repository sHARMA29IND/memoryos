# MemoryOS Architecture

## Overview

MemoryOS is a persistent cognition layer for AI systems. It provides long-term memory, semantic recall, episodic memory, retrieval orchestration, memory evolution, and explainable context assembly.

## System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                         API Gateway                              │
│              FastAPI · REST · WebSocket · OpenAPI               │
└────────────────────────────┬────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼
┌──────────────┐   ┌──────────────────┐   ┌──────────────────┐
│  Ingestion   │   │    Retrieval     │   │    Context       │
│   Pipeline   │   │  Orchestrator   │   │   Assembler      │
└──────┬───────┘   └────────┬─────────┘   └────────┬─────────┘
       │                    │                       │
       ▼                    ▼                       │
┌──────────────────────────────────────────────┐   │
│              Memory Store Service            │◄──┘
│   (embedding · graph nodes · metadata)       │
└──────┬──────────────┬──────────────┬─────────┘
       ▼              ▼              ▼
┌────────────┐ ┌────────────┐ ┌────────────┐
│ PostgreSQL │ │   Qdrant   │ │   Neo4j    │
│ (metadata) │ │ (vectors)  │ │  (graph)   │
└────────────┘ └────────────┘ └────────────┘
                                    ▲
                             ┌──────┴──────┐
                             │    Redis    │
                             │  (hot cache)│
                             └─────────────┘
```

## Memory Types

| Type | TTL | Use Case |
|------|-----|----------|
| short_term | 1 hour | Immediate context |
| working | 24 hours | Active session state |
| semantic | 365 days (decay) | Facts, knowledge |
| episodic | 180 days (decay) | Conversations, events |
| procedural | No decay | Skills, workflows |
| archived | Permanent | Compressed history |

## Retrieval Strategies

- **hybrid** (default): Weighted combination of semantic + temporal signals
- **semantic**: Pure vector similarity via Qdrant
- **temporal**: Recency-ordered from PostgreSQL
- **graph**: Entity-based traversal via Neo4j
- **task_aware**: Semantic + session/agent context filter

## Data Flow

### Ingestion
1. Content arrives via `/api/v1/ingest` or `/api/v1/memories`
2. Language detection (langdetect)
3. Entity extraction (regex-based proper noun detection)
4. Importance scoring (heuristic: length + source + keywords)
5. Embedding generation (sentence-transformers multilingual)
6. Parallel write to: PostgreSQL (metadata) + Qdrant (vector) + Neo4j (graph)

### Retrieval
1. Query arrives via `/api/v1/retrieve`
2. Query embedded with same model
3. Strategy-specific retrieval executed
4. Results merged and ranked
5. Access counts updated
6. Stats written to Redis

### Context Assembly
1. Retrieval executed with top_k=20
2. Token budget enforced (tiktoken cl100k_base)
3. Memories formatted with type/score/age metadata
4. Summaries used when full content exceeds budget
5. Assembled context string returned

## Background Jobs (Celery)

- **decay_cycle** (hourly): Applies exponential decay to importance scores, archives low-value memories
- **merge_duplicates** (daily 2AM UTC): Detects near-duplicate vectors, merges them
- **compress_session** (on-demand): Summarizes episodic memories from a session into one archived memory

## Security

- JWT access tokens (60min) + refresh tokens (30 days)
- API keys (SHA-256 hashed, prefix stored for display)
- Organization-level tenant isolation on all queries
- RBAC: owner / admin / member roles
- Rate limiting via NGINX (60 req/min per IP)
- All secrets via environment variables

## Performance Design

- Embedding model loaded once at startup (lru_cache)
- Redis hot cache for retrieval stats
- PostgreSQL connection pool (10 + 20 overflow)
- Qdrant async client
- Async throughout (asyncpg, neo4j async driver)
- Celery workers for CPU-heavy background tasks
