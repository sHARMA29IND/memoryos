from fastapi import APIRouter

from app.api.v1.endpoints import auth, memory, ingest, retrieve, context, analytics

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(memory.router, prefix="/memories", tags=["memory"])
router.include_router(ingest.router, prefix="/ingest", tags=["ingestion"])
router.include_router(retrieve.router, prefix="/retrieve", tags=["retrieval"])
router.include_router(context.router, prefix="/context", tags=["context"])
router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
