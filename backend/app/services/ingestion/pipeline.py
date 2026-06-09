"""
WHAT: Memory ingestion pipeline — processes incoming content into stored memories.
WHY:  Transforms raw text/data into embedded, indexed, graph-linked memory nodes.
HOW:  Called by /api/v1/ingest endpoint. Runs entity extraction, embedding, and parallel writes.
MODIFY: Add new content processors or embedding strategies here.
OWNER: Sahil Sharma · UDYAM-GJ-01-0058565 · © 2024-2026. Proprietary.
"""
import re

from langdetect import detect, LangDetectException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import IngestionSource, MemoryType
from app.models.user import User
from app.schemas.memory import IngestionRequest, MemoryCreate, MemoryOut
from app.services.memory.store import MemoryStoreService

_MAX_CHUNK_TOKENS = 400  # conservative margin below model's 512-token limit


def _detect_language(text: str) -> str:
    try:
        return detect(text[:500])
    except LangDetectException:
        return "en"


def _score_importance(content: str, source: str) -> float:
    score = 0.4
    words = len(content.split())
    if words > 50:
        score += 0.1
    if words > 200:
        score += 0.1
    score += {
        IngestionSource.USER_METADATA: 0.2,
        IngestionSource.WORKFLOW: 0.15,
        IngestionSource.AGENT_OUTPUT: 0.1,
        IngestionSource.CONVERSATION: 0.05,
    }.get(source, 0.0)
    for pattern in [r"\bremember\b", r"\bimportant\b", r"\bprefer\b", r"\bgoal\b", r"\btask\b"]:
        if re.search(pattern, content, re.IGNORECASE):
            score += 0.05
    return min(1.0, score)


def _extract_entities(content: str) -> list[str]:
    matches = re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b", content)
    stopwords = {"The", "A", "An", "In", "On", "At", "To", "For", "Of", "And", "Or"}
    return list({m for m in matches if m not in stopwords and len(m) > 2})[:20]


def _infer_memory_type(source: IngestionSource) -> MemoryType:
    return {
        IngestionSource.CONVERSATION: MemoryType.EPISODIC,
        IngestionSource.FILE: MemoryType.SEMANTIC,
        IngestionSource.AGENT_OUTPUT: MemoryType.PROCEDURAL,
        IngestionSource.API_EVENT: MemoryType.WORKING,
        IngestionSource.USER_METADATA: MemoryType.SEMANTIC,
        IngestionSource.WORKFLOW: MemoryType.PROCEDURAL,
        IngestionSource.TOOL_USAGE: MemoryType.PROCEDURAL,
    }.get(source, MemoryType.SEMANTIC)


def _chunk_by_tokens(content: str, max_tokens: int = _MAX_CHUNK_TOKENS) -> list[str]:
    """Split on sentence boundaries, respecting the embedding model's token limit."""
    from app.services.memory.embeddings import get_embedding_model
    tokenizer = get_embedding_model().tokenizer
    sentences = re.split(r"(?<=[.!?])\s+", content)
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    for s in sentences:
        s_len = len(tokenizer.encode(s, add_special_tokens=False))
        if current_len + s_len > max_tokens and current:
            chunks.append(" ".join(current).strip())
            current, current_len = [s], s_len
        else:
            current.append(s)
            current_len += s_len
    if current:
        chunks.append(" ".join(current).strip())
    return [c for c in chunks if c]


def _chunk(content: str, max_size: int = _MAX_CHUNK_TOKENS) -> list[str]:
    return _chunk_by_tokens(content, max_tokens=max_size)


# Backwards compatibility alias for tests and external callers.
# Keep this symbol name in place for legacy callers.


class IngestionPipeline:
    def __init__(self, db: AsyncSession) -> None:
        self.store = MemoryStoreService(db)

    async def process(self, user: User, data: IngestionRequest) -> list[MemoryOut]:
        memory_type = data.memory_type or _infer_memory_type(data.source)
        language = _detect_language(data.content)  # detect once for whole document
        results = []
        for chunk in _chunk_by_tokens(data.content):
            mem = await self.store.store(
                user,
                MemoryCreate(
                    content=chunk,
                    memory_type=memory_type,
                    source=data.source,
                    importance_score=_score_importance(chunk, data.source),
                    entities=_extract_entities(chunk),
                    session_id=data.session_id,
                    agent_id=data.agent_id,
                    meta={**data.meta, "language": language},
                ),
            )
            mem.language = language
            results.append(MemoryOut.model_validate(mem))
        return results
