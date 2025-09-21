def test_upsert_users_insert_and_update():
    from app.db.session import SessionLocal
    from app.repositories.user_repo import upsert_users

    s = SessionLocal()
    try:
        ins, upd = upsert_users(
            s,
            [
                {"external_id": 1, "name": "A", "username": "a", "email": "a@x.com"},
                {"external_id": 2, "name": "B", "username": "b", "email": "b@x.com"},
            ],
        )
        assert (ins, upd) == (2, 0)

        ins, upd = upsert_users(
            s,
            [
                {"external_id": 1, "name": "A2", "username": "a2", "email": "a2@x.com"},
            ],
        )
        assert (ins, upd) == (0, 1)
    finally:
        s.close()
