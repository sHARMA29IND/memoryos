from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user
from app.db.postgres.session import get_db
from app.models.user import User
from app.schemas.memory import ContextRequest, ContextResponse
from app.services.context.assembler import ContextAssembler

router = APIRouter()


@router.post("", response_model=ContextResponse)
async def assemble_context(
    data: ContextRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Assemble an optimal prompt context from memories.
    Enforces token budget, prioritizes by relevance/recency/importance,
    and optionally explains the assembly reasoning.
    """
    assembler = ContextAssembler(db)
    return await assembler.assemble(user, data)
