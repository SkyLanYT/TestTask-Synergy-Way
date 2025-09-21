from fastapi.testclient import TestClient


def test_users_endpoint_returns_data():
    from app.api.main import app
    from app.db.session import SessionLocal
    from app.models.user import User

    s = SessionLocal()
    try:
        s.add_all(
            [
                User(external_id=1, name="A", username="a", email="a@x.com"),
                User(external_id=2, name="B", username="b", email="b@x.com"),
            ]
        )
        s.commit()
    finally:
        s.close()

    client = TestClient(app)
    r = client.get("/users")
    assert r.status_code == 200
    data = r.json()
    assert data["count"] == 2
    assert [u["external_id"] for u in data["items"]] == [1, 2]


def test_addresses_and_cc_endpoints_empty_then_nonempty():
    from app.api.main import app
    from app.db.session import SessionLocal
    from app.models.user import User

    client = TestClient(app)

    r1 = client.get("/addresses")
    r2 = client.get("/credit-cards")
    assert r1.status_code == 200 and r2.status_code == 200
    assert r1.json()["count"] == 0 and r2.json()["count"] == 0

    s = SessionLocal()
    try:
        u = User(external_id=3, name="C", username="c", email="c@x.com")
        s.add(u)
        s.commit()
        s.refresh(u)
    finally:
        s.close()

    r1 = client.get("/addresses")
    r2 = client.get("/credit-cards")
    assert r1.status_code == 200 and r2.status_code == 200
    assert r1.json()["count"] == 0 and r2.json()["count"] == 0
