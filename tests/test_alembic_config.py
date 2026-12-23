from pathlib import Path


def test_alembic_env_uses_postgresql_metadata_and_transaction():
    source = Path("alembic/env.py").read_text(encoding="utf-8")

    assert "postgresql+psycopg2://" in source
    assert "target_metadata = Base.metadata" in source
    assert "with context.begin_transaction():\n            context.run_migrations()" in source
