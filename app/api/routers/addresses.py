from fastapi import APIRouter, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.address import Address

router = APIRouter()


@router.get("/")
def list_addresses(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    session: Session = SessionLocal()
    try:
        items = session.execute(select(Address).offset(offset).limit(limit)).scalars().all()
        total = session.execute(select(Address)).scalars().all()
        return {
            "items": [
                {
                    "id": a.id,
                    "user_id": a.user_id,
                    "street": a.street,
                    "city": a.city,
                    "state": a.state,
                    "country": a.country,
                    "zip_code": a.zip_code,
                    "created_at": str(a.created_at),
                }
                for a in items
            ],
            "count": len(items),
            "total": len(total),
            "offset": offset,
            "limit": limit,
        }
    finally:
        session.close()
