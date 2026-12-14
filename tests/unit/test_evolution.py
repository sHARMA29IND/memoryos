import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import MemoryStatus, MemoryType
from app.models.memory import Memory
from app.models.user import Organization, User
from app.services.evolution.engine import MemoryEvolutionEngine


@pytest.mark.asyncio
async def test_decay_cycle_handles_naive_timestamps(db: AsyncSession, org: Organization, user: User):
    naive_old = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=30)
    mem = Memory(
        id=uuid.uuid4(),
        organization_id=org.id,
        user_id=user.id,
        content="Decaying semantic memory",
        memory_type=MemoryType.SEMANTIC,
        source="api_event",
        importance_score=0.8,
        status=MemoryStatus.ACTIVE,
        created_at=naive_old,
        updated_at=naive_old,
    )
    db.add(mem)
    await db.flush()

    engine = MemoryEvolutionEngine(db)
    result = await engine.run_decay_cycle(org.id)
    assert result["processed"] >= 1
    assert mem.importance_score < 0.8


@pytest.mark.asyncio
async def test_merge_duplicates_skips_missing_qdrant_vectors(
    db: AsyncSession, org: Organization, user: User
):
    mem = Memory(
        id=uuid.uuid4(),
        organization_id=org.id,
        user_id=user.id,
        content="Orphan vector memory",
        memory_type=MemoryType.SEMANTIC,
        source="api_event",
        vector_id=str(uuid.uuid4()),
        status=MemoryStatus.ACTIVE,
    )
    db.add(mem)
    await db.flush()

    with patch("app.db.qdrant.client.get_qdrant_client") as mock_qdrant:
        mock_qdrant.return_value.retrieve = AsyncMock(return_value=[])
        engine = MemoryEvolutionEngine(db)
        result = await engine.merge_duplicates(user.id)
        assert result == {"merged": 0}
