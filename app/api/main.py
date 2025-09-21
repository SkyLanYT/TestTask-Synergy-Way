from time import sleep

from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from app.api.routers import addresses, credit_cards, users
from app.db.session import Base, engine

app = FastAPI(title="Synergy Way Test Task")


def init_db_with_retry(max_attempts: int = 30, delay_seconds: float = 2.0):
    for attempt in range(1, max_attempts + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            Base.metadata.create_all(bind=engine)
            return
        except OperationalError as exc:
            print(f"[startup] DB not ready (attempt {attempt}/{max_attempts}): {exc}")
            sleep(delay_seconds)
    raise RuntimeError("Database is not ready after retries")


@app.on_event("startup")
def on_startup():
    init_db_with_retry()


@app.get("/healthz")
def healthz():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok"}


app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(addresses.router, prefix="/addresses", tags=["addresses"])
app.include_router(credit_cards.router, prefix="/credit-cards", tags=["credit_cards"])
