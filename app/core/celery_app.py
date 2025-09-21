from celery import Celery

from app.core.config import settings

celery = Celery("synergy")
celery.conf.broker_url = settings.celery_broker_url
celery.conf.result_backend = settings.celery_result_backend
celery.conf.timezone = "UTC"

celery.conf.imports = (
    "app.tasks.users",
    "app.tasks.addresses",
    "app.tasks.credit_cards",
)

celery.autodiscover_tasks(["app.tasks"])

celery.conf.beat_schedule = {
    "fetch-users-every-10-min": {
        "task": "fetch_users",
        "schedule": 600.0,
    },
}

celery.conf.beat_schedule = {
    "fetch-users-every-10-min": {"task": "fetch_users", "schedule": 600.0},
    "enrich-addresses-every-15-min": {"task": "enrich_addresses", "schedule": 900.0},
    "enrich-cc-every-20-min": {"task": "enrich_credit_cards", "schedule": 1200.0},
}
