from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user
from app.db.postgres.session import get_db
from app.models.user import User
from app.schemas.memory import RetrievalRequest, RetrievalResponse
from app.services.retrieval.orchestrator import RetrievalOrchestrator

router = APIRouter()


@router.post("", response_model=RetrievalResponse)
async def retrieve(
    data: RetrievalRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Hybrid memory retrieval with semantic, temporal, and graph signals.
    Returns ranked memories with optional retrieval explanation.
    """
    orchestrator = RetrievalOrchestrator(db)
    return await orchestrator.retrieve(user, data)
