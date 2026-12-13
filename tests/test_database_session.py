
import importlib
import sys


def load_database_session(monkeypatch, database_url=None):
    if database_url is None:
        monkeypatch.delenv("DATABASE_URL", raising=False)
    else:
        monkeypatch.setenv("DATABASE_URL", database_url)
    sys.modules.pop("app.db.session", None)
    return importlib.import_module("app.db.session")


def test_database_url_defaults_to_local_postgresql(monkeypatch):
    session = load_database_session(monkeypatch)

    assert session.DATABASE_URL == (
        "postgresql://postgres:postgres@localhost:5432/scrum_db"
    )
