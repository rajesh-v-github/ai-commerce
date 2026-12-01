import os
from pathlib import Path
import random
import sys

# Make `backend/app` importable inside Vercel's Python serverless runtime
REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = REPO_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Configure serverless-safe defaults on Vercel before importing app settings/engine
if os.environ.get("VERCEL"):
    cloud_pg_url = (
        os.environ.get("DATABASE_URL", "").strip()
        or os.environ.get("POSTGRES_URL", "").strip()
        or os.environ.get("POSTGRES_PRISMA_URL", "").strip()
        or os.environ.get("NEON_DATABASE_URL", "").strip()
    )
    if not cloud_pg_url or cloud_pg_url == "sqlite:///./commerce.db":
        os.environ["DATABASE_URL"] = "sqlite:////tmp/commerce.db"
    else:
        os.environ["DATABASE_URL"] = cloud_pg_url

    current_upload_dir = os.environ.get("UPLOAD_DIR", "").strip()
    if not current_upload_dir or current_upload_dir.startswith("."):
        os.environ["UPLOAD_DIR"] = "/tmp/uploads"

    os.environ.setdefault(
        "JWT_SECRET_KEY",
        "soranogear-vercel-fallback-secret-override-in-project-env",
    )

from app.core.security import hash_password  # noqa: E402
from app.database.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models.cart_item import CartItem  # noqa: F401,E402
from app.models.order import Order, OrderItem  # noqa: F401,E402
from app.models.order_status_history import OrderStatusHistory  # noqa: F401,E402
from app.models.product import Product  # noqa: E402
from app.models.ticket import Ticket  # noqa: F401,E402
from app.models.ticket_message import TicketMessage  # noqa: F401,E402
from app.models.ticket_status_history import TicketStatusHistory  # noqa: F401,E402
from app.models.user import User  # noqa: E402
from app.services.product_service import ProductService  # noqa: E402
from seed_orders_and_tickets import (  # noqa: E402
    populate_missing_demo_order_items,
    seed_orders,
    seed_tickets,
)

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


def _bootstrap_serverless_sqlite_if_needed() -> None:
    db_url = os.environ.get("DATABASE_URL", "")
    if not db_url.startswith("sqlite"):
        return

    Base.metadata.create_all(bind=engine)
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
                populate_missing_demo_order_items(db, rng)
                seed_tickets(db, customers, support_user, rng)
                db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


_bootstrap_serverless_sqlite_if_needed()
