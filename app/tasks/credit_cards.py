from app.core.celery_app import celery
from app.db.session import SessionLocal
from app.models.credit_card import CreditCard
from app.models.user import User
from app.repositories.credit_card_repo import create_if_absent
from app.services.credit_card_service import fetch_cc_for_user


@celery.task(
    name="enrich_credit_cards",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def enrich_credit_cards_task(batch_limit: int = 20):
    session = SessionLocal()
    created = 0
    try:
        q = (
            session.query(User)
            .outerjoin(CreditCard, CreditCard.user_id == User.id)
            .filter(CreditCard.id.is_(None))
            .limit(batch_limit)
        )
        for u in q.all():
            data = fetch_cc_for_user()
            if create_if_absent(session, u.id, data):
                created += 1
        return {"created": created}
    finally:
        session.close()
