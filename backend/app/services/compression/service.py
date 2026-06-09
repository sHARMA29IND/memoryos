"""
Compression: summarizes clusters of memories to reduce storage and retrieval cost.
Uses the configured LLM provider for summarization.
"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import MemoryStatus, MemoryType
from app.models.memory import Memory
from app.models.user import User
from app.services.llm.provider import get_llm_provider


class CompressionService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def compress_episodic(self, user: User, session_id: str) -> Memory | None:
        """Summarize all episodic memories from a session into one archived memory."""
        result = await self.db.execute(
            select(Memory).where(
                Memory.user_id == user.id,
                Memory.session_id == session_id,
                Memory.memory_type == MemoryType.EPISODIC,
                Memory.status == MemoryStatus.ACTIVE,
            ).order_by(Memory.created_at)
        )
        memories = result.scalars().all()
        if len(memories) < 3:
            return None

        combined = "\n".join(f"- {m.content}" for m in memories)
        llm = get_llm_provider()
        summary = await llm.summarize(
            f"Summarize these conversation memories concisely:\n{combined}"
        )

        import uuid
        from datetime import datetime, timezone
        compressed = Memory(
            id=uuid.uuid4(),
            organization_id=user.organization_id,
            user_id=user.id,
            content=summary,
            summary=summary,
            memory_type=MemoryType.ARCHIVED,
            source="compression",
            importance_score=max(m.importance_score for m in memories),
            session_id=session_id,
            meta={"compressed_from": [str(m.id) for m in memories], "count": len(memories)},
        )
        self.db.add(compressed)

        # Archive originals
        for m in memories:
            m.status = MemoryStatus.ARCHIVED

        await self.db.flush()
        return compressed
