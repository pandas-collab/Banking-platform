"""Celery configuration for background tasks."""
from celery import Celery
from app.core.config import settings


def create_celery_app() -> Celery:
    """Create and configure Celery app."""
    celery_app = Celery(
        "banking_app",
        broker=settings.celery_broker_url,
        backend=settings.celery_result_backend,
        include=[
            "app.tasks.email_tasks",
            "app.tasks.sms_tasks",
            "app.tasks.statement_tasks",
            "app.tasks.kyc_tasks"
        ]
    )

    # Celery configuration
    celery_app.conf.update(
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        timezone="UTC",
        enable_utc=True,
        task_track_started=True,
        task_time_limit=30 * 60,  # 30 minutes
        task_soft_time_limit=25 * 60,  # 25 minutes
        worker_prefetch_multiplier=1,
        worker_max_tasks_per_child=1000,
    )

    return celery_app


# Global Celery app instance
celery_app = create_celery_app()


# Task decorator shortcut
task = celery_app.task
