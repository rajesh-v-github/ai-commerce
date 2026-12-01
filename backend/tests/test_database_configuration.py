from sqlalchemy import event
from sqlalchemy.pool import NullPool

from app.database.db import create_database_engine, normalize_database_url


def test_sqlite_engine_uses_thread_compatible_connection_option():
    engine = create_database_engine("sqlite:///:memory:")
    connection_options = {}

    @event.listens_for(engine, "do_connect")
    def capture_connection_options(_dialect, _connection_record, _args, kwargs):
        connection_options.update(kwargs)
        return engine.dialect.connect(*_args, **kwargs)

    try:
        assert engine.dialect.name == "sqlite"
        with engine.connect():
            pass
        assert connection_options["check_same_thread"] is False
    finally:
        engine.dispose()


def test_postgresql_url_uses_psycopg_driver():
    engine = create_database_engine(
        "postgresql://user:password@localhost/ai_commerce"
    )
    try:
        assert engine.dialect.name == "postgresql"
        assert engine.url.drivername == "postgresql+psycopg"
    finally:
        engine.dispose()


def test_neon_pooled_url_enforces_sslmode_and_nullpool():
    raw_neon_url = (
        "postgres://neondb_owner:secret@ep-super-boat-pooler.us-east-2.aws.neon.tech/neondb?pgbouncer=true"
    )
    normalized = normalize_database_url(raw_neon_url)
    assert normalized.startswith("postgresql+psycopg://")
    assert "sslmode=require" in normalized
    assert "pgbouncer" not in normalized

    engine = create_database_engine(raw_neon_url)
    try:
        assert isinstance(engine.pool, NullPool)
    finally:
        engine.dispose()
