from datetime import datetime, timezone

from app.db.redis.client import get_redis


async def record_usage(org_id: str, event_type: str, quantity: int = 1) -> None:
    """Increment per-org monthly usage counter."""
    redis = get_redis()
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    await redis.incrby(f"usage:{org_id}:{month}:{event_type}", quantity)


async def get_usage(org_id: str, event_type: str) -> int:
    redis = get_redis()
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    val = await redis.get(f"usage:{org_id}:{month}:{event_type}")
    return int(val) if val else 0
