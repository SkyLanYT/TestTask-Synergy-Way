from sqlalchemy import select

from app.tasks.users import fetch_users_task


def test_fetch_users_task_monkeypatch(monkeypatch):
    fake_rows = [
        {"external_id": 10, "name": "X", "username": "xx", "email": "x@y.z"},
        {"external_id": 11, "name": "Y", "username": "yy", "email": "y@y.z"},
    ]
    monkeypatch.setattr("app.tasks.users.fetch_users_from_api", lambda: fake_rows)

    res = fetch_users_task()
    assert res == {"inserted": 2, "updated": 0}

    from app.db.session import SessionLocal
    from app.models.user import User

    s = SessionLocal()
    try:
        got = s.execute(select(User).order_by(User.external_id)).scalars().all()
        assert [u.external_id for u in got] == [10, 11]
    finally:
        s.close()
