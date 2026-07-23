from celery import Celery

from src.config import get_settings

_settings = get_settings()

celery_app = Celery(
    "file_tasks",
    broker=_settings.redis_url,
    backend=None,
)
celery_app.conf.update(
    task_ignore_result=True,
    task_store_eager_result=False,
)
