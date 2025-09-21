from app.core.celery_app import celery
from app.db.session import SessionLocal
from app.models.address import Address
from app.models.user import User
from app.repositories.address_repo import create_if_absent
from app.services.address_service import fetch_address_for_user


@celery.task(
    name="enrich_addresses",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def enrich_addresses_task(batch_limit: int = 20):
    session = SessionLocal()
    created = 0
    try:
        q = (
            session.query(User)
            .outerjoin(Address, Address.user_id == User.id)
            .filter(Address.id.is_(None))
            .limit(batch_limit)
        )
        for u in q.all():
            data = fetch_address_for_user()
            if create_if_absent(session, u.id, data):
                created += 1
        return {"created": created}
    finally:
        session.close()
