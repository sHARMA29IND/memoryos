from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import enforce_plan_limits
from app.db.postgres.session import get_db
from app.models.user import User
from app.schemas.memory import IngestionRequest, MemoryOut
from app.services.ingestion.pipeline import IngestionPipeline

router = APIRouter()


@router.post("", response_model=list[MemoryOut], status_code=status.HTTP_201_CREATED)
async def ingest(
    data: IngestionRequest,
    user: User = Depends(enforce_plan_limits),
    db: AsyncSession = Depends(get_db),
):
    """
    Ingest raw content and extract structured memories.
    Automatically detects language, extracts entities, scores importance,
    and stores all derived memory types.
    """
    pipeline = IngestionPipeline(db)
    return await pipeline.process(user, data)
