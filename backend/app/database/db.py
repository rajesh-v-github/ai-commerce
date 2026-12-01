from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

_UNSUPPORTED_PG_QUERY_KEYS = {
    "pgbouncer",
    "connection_limit",
    "pool_timeout",
    "schema",
}


def _normalize_database_url(raw_url: str) -> str:
    url = (raw_url or "").strip().strip('"').strip("'")
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql+psycopg2://"):
        url = url.replace("postgresql+psycopg2://", "postgresql+psycopg://", 1)

    if url.startswith("postgresql+psycopg://") and "?" in url:
        parts = urlsplit(url)
        filtered_query = [
            (k, v)
            for k, v in parse_qsl(parts.query, keep_blank_values=True)
            if k.lower() not in _UNSUPPORTED_PG_QUERY_KEYS
        ]
        url = urlunsplit(
            (
                parts.scheme,
                parts.netloc,
                parts.path,
                urlencode(filtered_query),
                parts.fragment,
            )
        )
    return url


def create_database_engine(database_url: str) -> Engine:
    normalized_url = _normalize_database_url(database_url)
    is_sqlite = normalized_url.startswith("sqlite")
    connect_args = (
        {"check_same_thread": False}
        if is_sqlite
        else {"prepare_threshold": None}
    )
    return create_engine(
        normalized_url,
        connect_args=connect_args,
        pool_pre_ping=not is_sqlite,
    )


engine = create_database_engine(settings.DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
