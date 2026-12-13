import importlib

from app.core import config
from app.db import session as db_session


def load_database_session(monkeypatch, database_url: str):
    monkeypatch.setenv("DATABASE_URL", database_url)
    importlib.reload(config)
    importlib.reload(db_session)
    if hasattr(db_session, "DATABASE_URL"):
        db_session.DATABASE_URL = config.get_database_url()
    return db_session