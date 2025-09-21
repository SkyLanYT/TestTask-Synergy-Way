from app.core.celery_app import celery
from app.db.session import SessionLocal
from app.repositories.user_repo import upsert_users
from app.services.user_service import fetch_users_from_api


@celery.task(
    name="fetch_users",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def fetch_users_task():
    session = SessionLocal()
    try:
        rows = fetch_users_from_api()
        inserted, updated = upsert_users(session, rows)
        return {"inserted": inserted, "updated": updated}
    finally:
        session.close()
