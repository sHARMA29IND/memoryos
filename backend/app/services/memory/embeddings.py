import asyncio
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

from app.core.config import get_settings

_executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="embed")


@lru_cache
def get_embedding_model():
    settings = get_settings()
    if settings.app_env == "test":
        return None
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(settings.embedding_model, device=settings.embedding_device)


def embed_one(text: str) -> list[float]:
    """Synchronous — only call from thread pool, not directly from async context."""
    settings = get_settings()
    model = get_embedding_model()
    if model is None:
        return [0.0] * settings.embedding_dimension
    return model.encode([text], normalize_embeddings=True, show_progress_bar=False)[0].tolist()


async def embed_one_async(text: str) -> list[float]:
    """Non-blocking embedding — runs in thread pool to avoid blocking the event loop."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, embed_one, text)
