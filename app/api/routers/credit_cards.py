from fastapi import APIRouter, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.credit_card import CreditCard

router = APIRouter()


@router.get("/")
def list_credit_cards(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    session: Session = SessionLocal()
    try:
        items = session.execute(select(CreditCard).offset(offset).limit(limit)).scalars().all()
        total = session.execute(select(CreditCard)).scalars().all()
        return {
            "items": [
                {
                    "id": c.id,
                    "user_id": c.user_id,
                    "cc_number_masked": c.cc_number_masked,
                    "cc_type": c.cc_type,
                    "iban": c.iban,
                    "created_at": str(c.created_at),
                }
                for c in items
            ],
            "count": len(items),
            "total": len(total),
            "offset": offset,
            "limit": limit,
        }
    finally:
        session.close()
