from fastapi import APIRouter, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.user import User

router = APIRouter()


@router.get("/")
def list_users(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    session: Session = SessionLocal()
    try:
        items = session.execute(select(User).offset(offset).limit(limit)).scalars().all()
        total = session.execute(select(User)).scalars().all()
        return {
            "items": [
                {
                    "id": u.id,
                    "external_id": u.external_id,
                    "name": u.name,
                    "username": u.username,
                    "email": u.email,
                }
                for u in items
            ],
            "count": len(items),
            "total": len(total),
            "offset": offset,
            "limit": limit,
        }
    finally:
        session.close()
