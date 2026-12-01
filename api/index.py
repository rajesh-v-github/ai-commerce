from decimal import Decimal, ROUND_HALF_UP
import os
from pathlib import Path
import random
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
    """Normalize PostgreSQL URL without importing app.core.config or app.database.db."""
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

        if "?" in url:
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


_DEPLOYMENT_DB_STATUS: dict[str, object] = {
    "active_backend": "default",
    "configured_target": "default",
    "fallback_active": False,
    "fallback_reason": None,
}


def _probe_cloud_database_url(raw_url: str) -> tuple[bool, str, str | None]:
    """Validate whether a configured DATABASE_URL is reachable BEFORE importing app modules."""
    from sqlalchemy import create_engine, text

    normalized = _standalone_normalize_pg_url(raw_url)
    if not normalized or normalized == "sqlite:///./commerce.db":
        return False, "none", "No external cloud DATABASE_URL configured."

    if normalized.startswith("sqlite"):
        return True, "sqlite", None

    parsed = urlsplit(normalized)
    hostname = (parsed.hostname or "").lower()
    if hostname in {"localhost", "127.0.0.1", "0.0.0.0", "::1"}:
        return (
            False,
            "localhost_postgres",
            "Configured DATABASE_URL points to localhost/127.0.0.1, which runs only on your local machine and cannot be reached from Vercel cloud servers.",
        )

    probe_engine = None
    try:
        probe_engine = create_engine(
            normalized,
            connect_args={"prepare_threshold": None, "connect_timeout": 4},
            pool_pre_ping=True,
        )
        with probe_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "remote_postgres", None
    except Exception as exc:
        err_type = type(exc).__name__
        msg = str(exc).splitlines()[0][:180] if str(exc) else err_type
        if "@" in msg or "://" in msg or "password" in msg.lower():
            msg = f"{err_type}: Unable to establish connection to remote PostgreSQL host."
        return False, "remote_postgres", msg
    finally:
        if probe_engine is not None:
            probe_engine.dispose()


# Configure serverless-safe defaults on Vercel BEFORE importing any app.* module
if os.environ.get("VERCEL"):
    jwt_alg = _clean_env("JWT_ALGORITHM").upper()
    if jwt_alg in {"HS256", "HS384", "HS512"}:
        os.environ["JWT_ALGORITHM"] = jwt_alg
    else:
        os.environ["JWT_ALGORITHM"] = "HS256"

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
        _clean_env("DATABASE_URL")
        or _clean_env("POSTGRES_URL")
        or _clean_env("POSTGRES_PRISMA_URL")
        or _clean_env("NEON_DATABASE_URL")
    )
    if not candidate_db_url or candidate_db_url == "sqlite:///./commerce.db":
        os.environ["DATABASE_URL"] = "sqlite:////tmp/commerce.db"
        _DEPLOYMENT_DB_STATUS.update(
            {
                "active_backend": "sqlite_serverless",
                "configured_target": "none",
                "fallback_active": False,
                "fallback_reason": None,
            }
        )
    else:
        ok, target_kind, reason = _probe_cloud_database_url(candidate_db_url)
        if ok:
            os.environ["DATABASE_URL"] = _standalone_normalize_pg_url(candidate_db_url)
            _DEPLOYMENT_DB_STATUS.update(
                {
                    "active_backend": "postgresql"
                    if target_kind == "remote_postgres"
                    else target_kind,
                    "configured_target": target_kind,
                    "fallback_active": False,
                    "fallback_reason": None,
                }
            )
        else:
            os.environ["DATABASE_URL"] = "sqlite:////tmp/commerce.db"
            _DEPLOYMENT_DB_STATUS.update(
                {
                    "active_backend": "sqlite_serverless_fallback",
                    "configured_target": target_kind,
                    "fallback_active": True,
                    "fallback_reason": reason,
                }
            )

from sqlalchemy import inspect, or_, text  # noqa: E402

from app.core.logging import get_logger  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.database.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models.cart_item import CartItem  # noqa: F401,E402
from app.models.order import Order, OrderItem  # noqa: E402
from app.models.order_status_history import OrderStatusHistory  # noqa: F401,E402
from app.models.product import Product  # noqa: E402
from app.models.ticket import Ticket  # noqa: F401,E402
from app.models.ticket_message import TicketMessage  # noqa: F401,E402
from app.models.ticket_status_history import TicketStatusHistory  # noqa: F401,E402
from app.models.user import User  # noqa: E402
from app.services.ollama_service import check_ai_service_status  # noqa: E402
from app.services.product_service import ProductService  # noqa: E402
from seed_orders_and_tickets import (  # noqa: E402
    populate_missing_demo_order_items,
    seed_orders,
    seed_tickets,
)

logger = get_logger("ai_commerce.vercel_bootstrap")

_DEMO_PRODUCTS = [
    {"name": "Wireless Earbuds", "description": "Bluetooth earbuds with noise cancellation", "category": "Audio", "price": 2499, "stock": 40},
    {"name": "Bluetooth Speaker", "description": "Portable bluetooth speaker", "category": "Audio", "price": 2999, "stock": 20},
    {"name": "Gaming Mouse", "description": "RGB gaming mouse", "category": "Gaming Accessories", "price": 1499, "stock": 50},
    {"name": "Mechanical Keyboard", "description": "Gaming mechanical keyboard", "category": "Gaming Accessories", "price": 3499, "stock": 30},
    {"name": "Laptop Backpack", "description": "Business laptop backpack", "category": "Laptop Bags & Cases", "price": 1999, "stock": 25},
    {"name": "USB-C Hub", "description": "7-in-1 USB-C Hub", "category": "Computer Accessories", "price": 2499, "stock": 15},
    {"name": "Webcam HD", "description": "1080P conference webcam", "category": "Webcams & Video Conferencing", "price": 3299, "stock": 18},
    {"name": "Wireless Keyboard", "description": "Wireless office keyboard", "category": "Keyboards & Mice", "price": 1799, "stock": 35},
    {"name": "Wireless Mouse", "description": "Office wireless mouse", "category": "Keyboards & Mice", "price": 999, "stock": 45},
    {"name": "Laptop Pro 14", "description": "Business productivity laptop", "category": "Laptops", "price": 49999, "stock": 12},
    {"name": "Gaming Laptop X", "description": "High performance gaming laptop", "category": "Laptops", "price": 89999, "stock": 4},
    {"name": "Smart Watch", "description": "Fitness tracking smartwatch", "category": "Wearables", "price": 5999, "stock": 22},
    {"name": "Power Bank", "description": "20000mAh power bank", "category": "Power & Charging", "price": 1599, "stock": 60},
    {"name": "Bluetooth Headset", "description": "Call center bluetooth headset", "category": "Audio", "price": 3499, "stock": 27},
    {"name": "Monitor 24", "description": "24 inch IPS monitor", "category": "Monitors & Displays", "price": 9999, "stock": 5},
]

_EXPECTED_TABLE_COLUMNS: dict[str, list[tuple[str, str]]] = {
    "users": [
        ("full_name", "VARCHAR"),
        ("email", "VARCHAR"),
        ("phone", "VARCHAR"),
        ("shipping_address", "TEXT"),
        ("billing_address", "TEXT"),
        ("is_active", "BOOLEAN DEFAULT TRUE"),
        ("created_at", "TIMESTAMP"),
    ],
    "products": [
        ("brand", "VARCHAR"),
        ("sku", "VARCHAR"),
        ("image_url", "VARCHAR"),
        ("low_stock_threshold", "INTEGER DEFAULT 10"),
        ("is_active", "BOOLEAN DEFAULT TRUE"),
        ("specifications", "TEXT"),
        ("target_audience", "VARCHAR"),
        ("created_at", "TIMESTAMP"),
        ("updated_at", "TIMESTAMP"),
    ],
    "orders": [
        ("subtotal_amount", "NUMERIC(10, 2)"),
        ("shipping_amount", "NUMERIC(10, 2) DEFAULT 0"),
        ("tax_amount", "NUMERIC(10, 2) DEFAULT 0"),
        ("payment_method", "VARCHAR"),
        ("payment_status", "VARCHAR DEFAULT 'PAID'"),
        ("payment_reference", "VARCHAR"),
        ("shipping_full_name", "VARCHAR"),
        ("shipping_email", "VARCHAR"),
        ("shipping_phone", "VARCHAR"),
        ("shipping_address", "TEXT"),
        ("billing_address", "TEXT"),
        ("notes", "TEXT"),
        ("created_at", "TIMESTAMP"),
        ("updated_at", "TIMESTAMP"),
    ],
    "tickets": [
        ("ticket_number", "VARCHAR"),
    ],
}

_SEQUENCE_TABLES = (
    "users",
    "products",
    "orders",
    "order_items",
    "order_status_history",
    "cart_items",
    "tickets",
    "ticket_messages",
    "ticket_status_history",
)


def _redact_err(exc: Exception) -> str:
    err_type = type(exc).__name__
    raw = str(exc).splitlines()[0][:220] if str(exc) else err_type
    if "@" in raw or "://" in raw or "password" in raw.lower():
        return f"{err_type}: database error (credentials redacted)"
    return f"{err_type}: {raw}"


def _ensure_schema_columns() -> None:
    Base.metadata.create_all(bind=engine)
    is_pg = engine.dialect.name == "postgresql"
    with engine.begin() as conn:
        if is_pg:
            for table_name, cols in _EXPECTED_TABLE_COLUMNS.items():
                for col_name, col_ddl in cols:
                    conn.execute(
                        text(
                            f"ALTER TABLE IF EXISTS {table_name} "
                            f"ADD COLUMN IF NOT EXISTS {col_name} {col_ddl}"
                        )
                    )
        else:
            conn_inspector = inspect(conn)
            existing_tables = set(conn_inspector.get_table_names())
            for table_name, cols in _EXPECTED_TABLE_COLUMNS.items():
                if table_name not in existing_tables:
                    continue
                present = {
                    col["name"] for col in conn_inspector.get_columns(table_name)
                }
                for col_name, col_ddl in cols:
                    if col_name not in present:
                        conn.execute(
                            text(
                                f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_ddl}"
                            )
                        )


def _sync_postgres_sequences() -> None:
    if engine.dialect.name != "postgresql":
        return
    with engine.begin() as conn:
        for tbl in _SEQUENCE_TABLES:
            conn.execute(
                text(
                    f"""
                    SELECT setval(
                        pg_get_serial_sequence('{tbl}', 'id'),
                        COALESCE((SELECT MAX(id) FROM {tbl}), 1),
                        (SELECT MAX(id) FROM {tbl}) IS NOT NULL
                    )
                    """
                )
            )


def _repair_zero_total_orders(db) -> None:
    rng = random.Random(42)
    populate_missing_demo_order_items(db, rng)

    still_zero = (
        db.query(Order)
        .filter(
            or_(Order.total_amount.is_(None), Order.total_amount <= Decimal("0.00"))
        )
        .all()
    )
    if not still_zero:
        return

    products = (
        db.query(Product)
        .filter(Product.price.isnot(None))
        .order_by(Product.id.asc())
        .all()
    )
    for order in still_zero:
        if order.items:
            subtotal = sum(
                (
                    Decimal(str(it.unit_price or 0)) * int(it.quantity or 0)
                    for it in order.items
                ),
                Decimal("0.00"),
            )
            shipping = Decimal(str(order.shipping_amount or 0))
            order.subtotal_amount = subtotal
            order.total_amount = subtotal + shipping
            order.tax_amount = (
                subtotal * Decimal("0.18") / Decimal("1.18")
            ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        elif products:
            det_rng = random.Random(1000 + int(order.id or 0))
            picked = det_rng.sample(products, k=min(len(products), det_rng.randint(1, 3)))
            subtotal = Decimal("0.00")
            for prod in picked:
                qty = det_rng.randint(1, 2)
                unit_price = Decimal(str(prod.price))
                db.add(
                    OrderItem(
                        order=order,
                        product_id=prod.id,
                        product_name=prod.name,
                        quantity=qty,
                        unit_price=unit_price,
                    )
                )
                subtotal += unit_price * qty
            order.subtotal_amount = subtotal
            order.shipping_amount = Decimal("0.00")
            order.total_amount = subtotal
            order.tax_amount = (
                subtotal * Decimal("0.18") / Decimal("1.18")
            ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            order.payment_method = order.payment_method or "MOCK_CARD"
            order.payment_status = (
                "REFUNDED"
                if (order.status or "").upper() == "CANCELLED"
                else "PAID"
            )
    db.flush()


def _bootstrap_and_reconcile_database() -> None:
    try:
        _ensure_schema_columns()
    except Exception as exc:
        _DEPLOYMENT_DB_STATUS["schema_error"] = _redact_err(exc)
        logger.error("Database schema check failed: %s", exc)
        return

    db = SessionLocal()
    try:
        if db.query(User).count() == 0:
            shared_demo_hash = hash_password("Password123!")
            for idx in range(1, 11):
                db.add(
                    User(
                        username=f"customer{idx}",
                        full_name=f"Demo Customer {idx}",
                        email=f"customer{idx}@example.com",
                        password_hash=shared_demo_hash,
                        role="customer",
                        is_active=True,
                    )
                )
            db.add(
                User(
                    username="support1",
                    full_name="SoranoGear Support Executive",
                    email="support1@soranotech.com",
                    password_hash=shared_demo_hash,
                    role="support",
                    is_active=True,
                )
            )
            db.commit()

        if db.query(Product).count() == 0:
            for item in _DEMO_PRODUCTS:
                db.add(Product(**item))
            db.commit()

        ProductService.ensure_catalog_defaults(db)

        if db.query(Order).count() == 0:
            rng = random.Random(42)
            customers = (
                db.query(User)
                .filter(User.role == "customer")
                .order_by(User.id.asc())
                .all()
            )
            support_user = db.query(User).filter(User.role == "support").first()
            if customers and support_user:
                seed_orders(db, customers, rng)
                seed_tickets(db, customers, support_user, rng)
                db.commit()

        _repair_zero_total_orders(db)
        db.commit()
    except Exception as exc:
        db.rollback()
        _DEPLOYMENT_DB_STATUS["bootstrap_error"] = _redact_err(exc)
        logger.error("Database bootstrap/reconcile failed: %s", exc)
    finally:
        db.close()

    try:
        _sync_postgres_sequences()
    except Exception as exc:
        logger.warning("PostgreSQL sequence sync skipped: %s", exc)


_bootstrap_and_reconcile_database()


@app.get("/api/deployment-status", tags=["health"])
def deployment_status():
    catalog_summary: dict[str, object] = {}
    db = SessionLocal()
    try:
        orders_total = db.query(Order).count()
        zero_orders = (
            db.query(Order)
            .filter(
                or_(Order.total_amount.is_(None), Order.total_amount <= Decimal("0.00"))
            )
            .count()
        )
        products_total = db.query(Product).count()
        catalog_summary = {
            "products": products_total,
            "orders": orders_total,
            "zero_total_orders": zero_orders,
        }
    except Exception as exc:
        catalog_summary = {"query_error": _redact_err(exc)}
    finally:
        db.close()

    ai_info = check_ai_service_status()
    return {
        "status": "ok",
        "database": _DEPLOYMENT_DB_STATUS,
        "catalog": catalog_summary,
        "ai": {
            "mode": ai_info.get("mode"),
            "fallback_configured": ai_info.get("fallback_configured"),
            "fallback_model": ai_info.get("fallback_model"),
        },
    }
