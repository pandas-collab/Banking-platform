broker_url=settings.REDIS_URL,
    result_backend=settings.REDIS_URL,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_disable_rate_limits=False,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_max_tasks_per_child=1000,
    task_reject_on_worker_lost=True,
    task_ignore_result=False,
    result_expires=3600,  # 1 hour
    broker_connection_retry_on_startup=True,
    broker_connection_retry=True,
    broker_connection_max_retries=10,
)

# Define task queues
celery_app.conf.task_routes = {
    "app.tasks.email.*": {"queue": "email"},
    "app.tasks.notifications.*": {"queue": "notifications"},
    "app.tasks.transactions.*": {"queue": "transactions"},
    "app.tasks.kyc.*": {"queue": "kyc"},
    "app.tasks.reports.*": {"queue": "reports"},
    "app.tasks.maintenance.*": {"queue": "maintenance"},
}

# Configure queues
celery_app.conf.task_default_queue = "default"
celery_app.conf.task_queues = (
    Queue("default", routing_key="default"),
    Queue("email", routing_key="email"),
    Queue("notifications", routing_key="notifications"),
    Queue("transactions", routing_key="transactions"),
    Queue("kyc", routing_key="kyc"),
    Queue("reports", routing_key="reports"),
    Queue("maintenance", routing_key="maintenance"),
)

# Task retry configuration
celery_app.conf.task_annotations = {
    "*": {
        "rate_limit": "10/s",
        "retry_kwargs": {
            "max_retries": 3,
            "countdown": 60,
        },
    },
    "app.tasks.email.*": {
        "rate_limit": "50/m",
        "retry_kwargs": {
            "max_retries": 5,
            "countdown": 30,
        },
    },
    "app.tasks.notifications.*": {
        "rate_limit": "100/m",
        "retry_kwargs": {
            "max_retries": 3,
            "countdown": 10,
        },
    },
    "app.tasks.transactions.*": {
        "rate_limit": "20/s",
        "retry_kwargs": {
            "max_retries": 5,
            "countdown": 5,
        },
    },
}

# Beat schedule for periodic tasks
celery_app.conf.beat_schedule = {
    "daily-account-maintenance": {
        "task": "app.tasks.maintenance.daily_account_maintenance",
        "schedule": 86400.0,  # Run daily
    },
    "transaction-reconciliation": {
        "task": "app.tasks.transactions.reconcile_transactions",
        "schedule": 3600.0,  # Run hourly
    },
    "kyc-status-check": {
        "task": "app.tasks.kyc.check_pending_kyc",
        "schedule": 1800.0,  # Run every 30 minutes
    },
    "cleanup-expired-tokens": {
        "task": "app.tasks.maintenance.cleanup_expired_tokens",
        "schedule": 3600.0,  # Run hourly
    },
    "generate-daily-reports": {
        "task": "app.tasks.reports.generate_daily_reports",
        "schedule": 86400.0,  # Run daily
    },
}

# Auto-discover tasks from all registered Django apps
celery_app.autodiscover_tasks([
    "app.tasks.email",
    "app.tasks.notifications", 
    "app.tasks.transactions",
    "app.tasks.kyc",
    "app.tasks.reports",
    "app.tasks.maintenance",
])

# Error handling configuration
celery_app.conf.task_reject_on_worker_lost = True
celery_app.conf.worker_hijack_root_logger = False
celery_app.conf.worker_log_color = False

# Security configuration
if settings.ENVIRONMENT == "production":
    celery_app.conf.task_always_eager = False
    celery_app.conf.task_eager_propagates = False
    celery_app.conf.worker_disable_rate_limits = False
else:
    # Development/testing configuration
    celery_app.conf.task_always_eager = False
    celery_app.conf.task_eager_propagates = True

# Signal handlers
from celery.signals import task_prerun, task_postrun, task_failure, worker_ready

@task_prerun.connect
def task_prerun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, **kwds):
    """Log task start"""
    pass

@task_postrun.connect
def task_postrun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, retval=None, state=None, **kwds):
    """Log task completion"""
    pass

@task_failure.connect
def task_failure_handler(sender=None, task_id=None, exception=None, traceback=None, einfo=None, **kwds):
    """Handle task failures"""
    pass

@worker_ready.connect
def worker_ready_handler(sender=None, **kwargs):
    """Handle worker ready event"""
    pass

# Health check task
@celery_app.task(bind=True, name="app.tasks.health_check")
def health_check(self):
    """Health check task for monitoring"""
    return {"status": "healthy", "worker_id": self.request.id}

# Task decorator for common error handling
def banking_task(bind=True, autoretry_for=(Exception,), retry_kwargs=None, **kwargs):
    """Custom task decorator with banking-specific error handling"""
    if retry_kwargs is None:
        retry_kwargs = {"max_retries": 3, "countdown": 60}
    
    return celery_app.task(
        bind=bind,
        autoretry_for=autoretry_for,
        retry_kwargs=retry_kwargs,
        **kwargs
    )

if __name__ == "__main__":
    celery_app.start()