from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


def upsert_users(session: Session, rows: list[dict]) -> tuple[int, int]:
    inserted = 0
    updated = 0

    for row in rows:
        ext_id = row["external_id"]
        stmt = select(User).where(User.external_id == ext_id)
        obj = session.execute(stmt).scalar_one_or_none()

        if obj is None:
            obj = User(**row)
            session.add(obj)
            inserted += 1
        else:
            changed = False
            for k in ("name", "username", "email"):
                new_val = row.get(k)
                if new_val is not None and getattr(obj, k) != new_val:
                    setattr(obj, k, new_val)
                    changed = True
            if changed:
                updated += 1

    session.commit()
    return inserted, updated
