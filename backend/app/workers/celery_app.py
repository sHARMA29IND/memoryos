from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "memoryos",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    # Persistent schedule via RedBeat — survives beat restarts
    beat_scheduler="redbeat.RedBeatScheduler",
    redbeat_redis_url=settings.redis_url,
)

celery_app.conf.beat_schedule = {
    "decay-cycle-hourly": {
        "task": "app.workers.tasks.dispatch_decay_cycle",
        "schedule": crontab(minute=0),
    },
    "merge-duplicates-daily": {
        "task": "app.workers.tasks.dispatch_merge_duplicates",
        "schedule": crontab(hour=2, minute=0),
    },
}
