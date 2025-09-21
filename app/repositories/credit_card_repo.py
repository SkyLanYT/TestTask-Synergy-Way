from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.credit_card import CreditCard


def create_if_absent(session: Session, user_id: int, data: dict) -> bool:
    obj = session.execute(
        select(CreditCard).where(CreditCard.user_id == user_id)
    ).scalar_one_or_none()
    if obj:
        return False
    session.add(CreditCard(user_id=user_id, **data))
    session.commit()
    return True
