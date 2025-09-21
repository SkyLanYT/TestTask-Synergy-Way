import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"

engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    future=True,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture(autouse=True)
def _db(monkeypatch):
    from app.db.session import Base

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    import app.db.session as db_session

    db_session.engine = engine
    db_session.SessionLocal = TestingSession

    import app.api.routers.users as users_router

    users_router.SessionLocal = TestingSession

    import app.api.routers.addresses as addresses_router

    addresses_router.SessionLocal = TestingSession

    import app.api.routers.credit_cards as cc_router

    cc_router.SessionLocal = TestingSession

    import app.tasks.users as users_task

    users_task.SessionLocal = TestingSession

    import app.tasks.addresses as addr_task

    addr_task.SessionLocal = TestingSession

    import app.tasks.credit_cards as cc_task

    cc_task.SessionLocal = TestingSession

    yield
