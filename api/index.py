import os
from pathlib import Path
import sys
from urllib.parse import parse_qsl, quote, unquote, urlencode, urlsplit, urlunsplit

# Make `backend/app` importable inside Vercel's Python serverless runtime
REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = REPO_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

_UNSUPPORTED_PG_QUERY_KEYS = {
    "pgbouncer",
    "connection_limit",
    "pool_timeout",
    "schema",
}


def _clean_env(key: str) -> str:
    return os.environ.get(key, "").strip().strip('"').strip("'")


def _standalone_normalize_pg_url(raw_url: str) -> str:
    """Normalize Neon / PostgreSQL URL without importing app.core.config prematurely."""
    url = (raw_url or "").strip().strip('"').strip("'")
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql+psycopg2://"):
        url = url.replace("postgresql+psycopg2://", "postgresql+psycopg://", 1)

    if url.startswith("postgresql+psycopg://"):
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
        url = f"{scheme}://{authority}{rest}"

        parts = urlsplit(url)
        query_pairs = [
            (k, v)
            for k, v in parse_qsl(parts.query, keep_blank_values=True)
            if k.lower() not in _UNSUPPORTED_PG_QUERY_KEYS
        ]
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


def _probe_cloud_database_url(raw_url: str) -> tuple[bool, str]:
    """Verify Neon / PostgreSQL URL reachability before initializing SQLAlchemy engine."""
    from sqlalchemy import create_engine, text
    from sqlalchemy.pool import NullPool

    normalized = _standalone_normalize_pg_url(raw_url)
    if not normalized or normalized == "sqlite:///./commerce.db":
        return False, "none"

    if normalized.startswith("sqlite"):
        return True, "sqlite"

    parsed = urlsplit(normalized)
    hostname = (parsed.hostname or "").lower()
    if hostname in {"localhost", "127.0.0.1", "0.0.0.0", "::1"}:
        return False, "localhost_postgres"

    probe_engine = None
    try:
        probe_engine = create_engine(
            normalized,
            poolclass=NullPool,
            connect_args={"prepare_threshold": None, "connect_timeout": 5},
        )
        with probe_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "neon_postgres" if hostname.endswith(".neon.tech") else "remote_postgres"
    except Exception:
        return False, "remote_postgres"
    finally:
        if probe_engine is not None:
            probe_engine.dispose()


if os.environ.get("VERCEL"):
    jwt_alg = _clean_env("JWT_ALGORITHM").upper()
    os.environ["JWT_ALGORITHM"] = (
        jwt_alg if jwt_alg in {"HS256", "HS384", "HS512"} else "HS256"
    )

    for ai_key in ("AI_FALLBACK_BASE_URL", "AI_FALLBACK_API_KEY", "AI_FALLBACK_MODEL"):
        val = _clean_env(ai_key)
        if val:
            os.environ[ai_key] = val

    current_upload_dir = _clean_env("UPLOAD_DIR")
    if not current_upload_dir or current_upload_dir.startswith("."):
        os.environ["UPLOAD_DIR"] = "/tmp/uploads"

    os.environ.setdefault(
        "JWT_SECRET_KEY",
        "soranogear-vercel-fallback-secret-override-in-project-env",
    )

    candidate_db_url = (
        _clean_env("NEON_DATABASE_URL")
        or _clean_env("DATABASE_URL")
        or _clean_env("POSTGRES_URL")
        or _clean_env("POSTGRES_PRISMA_URL")
    )
    if candidate_db_url and candidate_db_url != "sqlite:///./commerce.db":
        reachable, _ = _probe_cloud_database_url(candidate_db_url)
        if reachable:
            os.environ["DATABASE_URL"] = _standalone_normalize_pg_url(candidate_db_url)
        else:
            os.environ["DATABASE_URL"] = "sqlite:////tmp/commerce.db"
    else:
        os.environ["DATABASE_URL"] = "sqlite:////tmp/commerce.db"

from app.core.logging import get_logger  # noqa: E402
from app.database.bootstrap_dataset import provision_cloud_database  # noqa: E402
from app.database.db import engine  # noqa: E402
from app.main import app  # noqa: E402

logger = get_logger("ai_commerce.vercel")

try:
    provision_cloud_database(engine)
except Exception as exc:
    logger.error("Cloud database bootstrap failed: %s", type(exc).__name__)
