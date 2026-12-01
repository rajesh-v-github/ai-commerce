import os
from urllib.parse import parse_qsl, quote, unquote, urlencode, urlsplit, urlunsplit

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import settings

_UNSUPPORTED_PG_QUERY_KEYS = {
    "pgbouncer",
    "connection_limit",
    "pool_timeout",
    "schema",
}


def _escape_multiple_at_in_authority(url: str) -> str:
    if "://" not in url:
        return url
    scheme, remainder = url.split("://", 1)
    slash_idx = remainder.find("/")
    q_idx = remainder.find("?")
    cut_candidates = [idx for idx in (slash_idx, q_idx) if idx != -1]
    cut_idx = min(cut_candidates) if cut_candidates else len(remainder)
    authority = remainder[:cut_idx]
    rest = remainder[cut_idx:]

    if authority.count("@") > 1:
        userinfo, hostport = authority.rsplit("@", 1)
        if ":" in userinfo:
            username, password = userinfo.split(":", 1)
            encoded_pwd = quote(unquote(password), safe="")
            authority = f"{username}:{encoded_pwd}@{hostport}"
    return f"{scheme}://{authority}{rest}"


def normalize_database_url(raw_url: str) -> str:
    url = (raw_url or "").strip().strip('"').strip("'")
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql+psycopg2://"):
        url = url.replace("postgresql+psycopg2://", "postgresql+psycopg://", 1)

    if url.startswith("postgresql+psycopg://"):
        url = _escape_multiple_at_in_authority(url)
        parts = urlsplit(url)
        query_pairs = [
            (k, v)
            for k, v in parse_qsl(parts.query, keep_blank_values=True)
            if k.lower() not in _UNSUPPORTED_PG_QUERY_KEYS
        ]
        # Enforce TLS (`sslmode=require`) automatically on Neon Serverless PostgreSQL hosts
        hostname = (parts.hostname or "").lower()
        has_sslmode = any(k.lower() == "sslmode" for k, _ in query_pairs)
        if hostname.endswith(".neon.tech") and not has_sslmode:
            query_pairs.append(("sslmode", "require"))

        url = urlunsplit(
            (
                parts.scheme,
                parts.netloc,
                parts.path,
                urlencode(query_pairs),
                parts.fragment,
            )
        )
    return url


def create_database_engine(database_url: str) -> Engine:
    normalized_url = normalize_database_url(database_url)
    is_sqlite = normalized_url.startswith("sqlite")

    if is_sqlite:
        return create_engine(
            normalized_url,
            connect_args={"check_same_thread": False},
        )

    parsed = urlsplit(normalized_url)
    hostname = (parsed.hostname or "").lower()
    use_serverless_null_pool = bool(
        os.environ.get("VERCEL") or "-pooler." in hostname
    )

    connect_args = {
        "prepare_threshold": None,
        "connect_timeout": 10,
    }

    if use_serverless_null_pool:
        return create_engine(
            normalized_url,
            poolclass=NullPool,
            connect_args=connect_args,
        )

    return create_engine(
        normalized_url,
        connect_args=connect_args,
        pool_pre_ping=True,
        pool_recycle=300,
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
