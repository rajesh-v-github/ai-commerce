from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
import random

from sqlalchemy import inspect, or_, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import get_logger
from app.core.security import hash_password
from app.database.db import Base, SessionLocal, engine
from app.models.cart_item import CartItem  # noqa: F401
from app.models.order import Order, OrderItem
from app.models.order_status_history import OrderStatusHistory
from app.models.product import Product
from app.models.ticket import Ticket
from app.models.ticket_message import TicketMessage
from app.models.ticket_status_history import TicketStatusHistory  # noqa: F401
from app.models.user import User
from app.services.product_service import ProductService

logger = get_logger("ai_commerce.database.bootstrap")

INITIAL_ORDER_COUNT = 30
CUSTOMER_USERNAMES = tuple(f"customer{number}" for number in range(1, 11))
ORDER_STATUSES = ("PROCESSING", "SHIPPED", "DELIVERED", "CANCELLED")
TICKET_STATUSES = ("OPEN", "IN_PROGRESS", "RESOLVED")

INITIAL_CATALOG_PRODUCTS = (
    {
        "name": "Wireless Earbuds",
        "description": "Bluetooth earbuds with noise cancellation",
        "category": "Audio",
        "price": Decimal("2499.00"),
        "stock": 40,
    },
    {
        "name": "Bluetooth Speaker",
        "description": "Portable bluetooth speaker",
        "category": "Audio",
        "price": Decimal("2999.00"),
        "stock": 20,
    },
    {
        "name": "Gaming Mouse",
        "description": "RGB gaming mouse",
        "category": "Gaming Accessories",
        "price": Decimal("1499.00"),
        "stock": 50,
    },
    {
        "name": "Mechanical Keyboard",
        "description": "Gaming mechanical keyboard",
        "category": "Gaming Accessories",
        "price": Decimal("3499.00"),
        "stock": 30,
    },
    {
        "name": "Laptop Backpack",
        "description": "Business laptop backpack",
        "category": "Laptop Bags & Cases",
        "price": Decimal("1999.00"),
        "stock": 25,
    },
    {
        "name": "USB-C Hub",
        "description": "7-in-1 USB-C Hub",
        "category": "Computer Accessories",
        "price": Decimal("2499.00"),
        "stock": 15,
    },
    {
        "name": "Webcam HD",
        "description": "1080P conference webcam",
        "category": "Webcams & Video Conferencing",
        "price": Decimal("3299.00"),
        "stock": 18,
    },
    {
        "name": "Wireless Keyboard",
        "description": "Wireless office keyboard",
        "category": "Keyboards & Mice",
        "price": Decimal("1799.00"),
        "stock": 35,
    },
    {
        "name": "Wireless Mouse",
        "description": "Office wireless mouse",
        "category": "Keyboards & Mice",
        "price": Decimal("999.00"),
        "stock": 45,
    },
    {
        "name": "Laptop Pro 14",
        "description": "Business productivity laptop",
        "category": "Laptops",
        "price": Decimal("49999.00"),
        "stock": 12,
    },
    {
        "name": "Gaming Laptop X",
        "description": "High performance gaming laptop",
        "category": "Laptops",
        "price": Decimal("89999.00"),
        "stock": 4,
    },
    {
        "name": "Smart Watch",
        "description": "Fitness tracking smartwatch",
        "category": "Wearables",
        "price": Decimal("5999.00"),
        "stock": 22,
    },
    {
        "name": "Power Bank",
        "description": "20000mAh power bank",
        "category": "Power & Charging",
        "price": Decimal("1599.00"),
        "stock": 60,
    },
    {
        "name": "Bluetooth Headset",
        "description": "Call center bluetooth headset",
        "category": "Audio",
        "price": Decimal("3499.00"),
        "stock": 27,
    },
    {
        "name": "Monitor 24",
        "description": "24 inch IPS monitor",
        "category": "Monitors & Displays",
        "price": Decimal("9999.00"),
        "stock": 5,
    },
)

SUPPORT_TICKET_SCENARIOS = (
    (
        "Order delayed",
        "My order has not arrived yet.",
        "Could you please check the delivery status?",
        "We are checking the delivery status and will update you.",
    ),
    (
        "Received damaged item",
        "The product arrived damaged.",
        "Please help me with the damaged item.",
        "Sorry about that. We will review the issue and help with next steps.",
    ),
    (
        "Refund request",
        "I would like to request a refund.",
        "Can you help me with the refund process?",
        "We will review your request and share an update.",
    ),
    (
        "Wrong product delivered",
        "I received a different product from the one I ordered.",
        "Please help me resolve this order issue.",
        "We are reviewing the order details and will assist you.",
    ),
    (
        "Payment issue",
        "I have a question about a payment for my order.",
        "Could you check the payment status?",
        "We will check the payment details and get back to you.",
    ),
    (
        "Address update request",
        "I need help updating my delivery address.",
        "Can you let me know whether the address can be changed?",
        "We will check whether the address can still be updated.",
    ),
    (
        "Delivery tracking issue",
        "The tracking information has not changed.",
        "Could you check the latest tracking update?",
        "We will review the tracking information and update you.",
    ),
    (
        "Return request",
        "I would like to return an item.",
        "Please tell me how to start a return.",
        "We will review the return request and share the next steps.",
    ),
    (
        "Discount not applied",
        "A discount was not applied to my order.",
        "Can you check whether the discount can be applied?",
        "We will review the order and discount details.",
    ),
    (
        "Package missing items",
        "An item is missing from my package.",
        "Please help me with the missing item.",
        "We will check the order contents and follow up with you.",
    ),
)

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
        ("TicketNumber", "VARCHAR"),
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


def ensure_schema_columns(target_engine: Engine = engine) -> None:
    Base.metadata.create_all(bind=target_engine)
    is_pg = target_engine.dialect.name == "postgresql"
    with target_engine.begin() as conn:
        if is_pg:
            for table_name, cols in _EXPECTED_TABLE_COLUMNS.items():
                for col_name, col_ddl in cols:
                    sql_col = f'"{col_name}"' if any(c.isupper() for c in col_name) else col_name
                    conn.execute(
                        text(
                            f"ALTER TABLE IF EXISTS {table_name} "
                            f"ADD COLUMN IF NOT EXISTS {sql_col} {col_ddl}"
                        )
                    )
        else:
            conn_inspector = inspect(conn)
            existing_tables = set(conn_inspector.get_table_names())
            for table_name, cols in _EXPECTED_TABLE_COLUMNS.items():
                if table_name not in existing_tables:
                    continue
                present = {
                    col["name"].lower() for col in conn_inspector.get_columns(table_name)
                }
                for col_name, col_ddl in cols:
                    if col_name.lower() not in present:
                        sql_col = f'"{col_name}"' if any(c.isupper() for c in col_name) else col_name
                        conn.execute(
                            text(
                                f"ALTER TABLE {table_name} ADD COLUMN {sql_col} {col_ddl}"
                            )
                        )


def sync_postgres_sequences(target_engine: Engine = engine) -> None:
    if target_engine.dialect.name != "postgresql":
        return
    with target_engine.begin() as conn:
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


def reconcile_missing_order_items(db: Session, rng: random.Random) -> int:
    repaired_existing = 0
    zero_total_orders = (
        db.query(Order)
        .filter(
            or_(Order.total_amount.is_(None), Order.total_amount <= Decimal("0.00"))
        )
        .all()
    )
    for order in zero_total_orders:
        if order.items:
            recomputed = sum(
                (
                    Decimal(str(it.unit_price or 0)) * int(it.quantity or 0)
                    for it in order.items
                ),
                Decimal("0.00"),
            )
            if recomputed > Decimal("0.00"):
                shipping = Decimal(str(order.shipping_amount or 0))
                order.subtotal_amount = recomputed
                order.total_amount = recomputed + shipping
                order.tax_amount = (
                    recomputed * Decimal("0.18") / Decimal("1.18")
                ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                repaired_existing += 1

    imported_orders = (
        db.query(Order)
        .filter(
            or_(
                Order.idempotency_key.like("seed-demo-order-%"),
                Order.idempotency_key.like("seed-ORD-%"),
                Order.idempotency_key.like("initial-order-%"),
            )
        )
        .all()
    )
    orders_without_items = [order for order in imported_orders if not order.items]
    if not orders_without_items:
        if repaired_existing:
            db.flush()
        return repaired_existing

    products = (
        db.query(Product)
        .filter(Product.price.isnot(None))
        .order_by(Product.id.asc())
        .all()
    )
    if not products:
        raise RuntimeError(
            "Cannot populate order items because the product catalog is empty."
        )

    now = datetime.utcnow()
    for idx, order in enumerate(orders_without_items):
        selected_products = rng.sample(
            products,
            k=min(len(products), rng.randint(1, 3)),
        )
        order_total = Decimal("0.00")
        for product in selected_products:
            quantity = rng.randint(1, 3)
            unit_price = Decimal(str(product.price))
            db.add(
                OrderItem(
                    order=order,
                    product_id=product.id,
                    product_name=product.name,
                    quantity=quantity,
                    unit_price=unit_price,
                )
            )
            order_total += unit_price * quantity

        order.total_amount = order_total
        order.subtotal_amount = order_total
        order.shipping_amount = Decimal("0.00")
        order.tax_amount = (
            order_total * Decimal("0.18") / Decimal("1.18")
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        order.payment_method = order.payment_method or "MOCK_CARD"
        order.payment_status = (
            "REFUNDED"
            if (order.status or "").upper() == "CANCELLED"
            else "PAID"
        )
        order.payment_reference = (
            order.payment_reference or f"MOCK-SEED-{order.order_number}"
        )
        if order.customer is not None:
            order.shipping_full_name = (
                order.shipping_full_name
                or order.customer.full_name
                or order.customer.username
            )
            order.shipping_email = order.shipping_email or order.customer.email
            order.shipping_phone = order.shipping_phone or order.customer.phone
            order.shipping_address = (
                order.shipping_address or order.customer.shipping_address
            )
            order.billing_address = (
                order.billing_address or order.customer.billing_address
            )
        if order.created_at is None:
            days_ago = (len(orders_without_items) - idx) % 13
            ts = now - timedelta(days=days_ago, hours=(idx * 3) % 18)
            order.created_at = ts
            order.updated_at = ts
        if not order.status_history:
            db.add(
                OrderStatusHistory(
                    order=order,
                    changed_by_user_id=order.customer_id,
                    old_status=None,
                    new_status=(order.status or "PROCESSING").upper(),
                    note="Historical order imported into OfficeGear fulfillment ledger",
                    changed_at=order.created_at or now,
                )
            )

    db.flush()
    return len(orders_without_items) + repaired_existing


def _provision_initial_orders(db: Session, customers: list[User], rng: random.Random) -> int:
    existing_count = db.query(Order).count()
    if existing_count >= INITIAL_ORDER_COUNT:
        reconcile_missing_order_items(db, rng)
        return 0

    orders_added = 0
    sequence = 1
    now = datetime.utcnow()

    while existing_count + orders_added < INITIAL_ORDER_COUNT:
        idempotency_key = f"initial-order-{sequence:03d}"
        order_number = f"ORD-{sequence:03d}"
        seq_idx = sequence
        sequence += 1

        if (
            db.query(Order).filter(Order.idempotency_key == idempotency_key).first()
            or db.query(Order).filter(Order.order_number == order_number).first()
        ):
            continue

        customer = rng.choice(customers)
        days_ago = (INITIAL_ORDER_COUNT - seq_idx) % 13
        created_ts = now - timedelta(days=days_ago, hours=(seq_idx * 3) % 18)
        db.add(
            Order(
                order_number=order_number,
                customer_name=customer.username,
                customer_id=customer.id,
                total_amount=Decimal("0.00"),
                status=rng.choice(ORDER_STATUSES),
                idempotency_key=idempotency_key,
                created_at=created_ts,
                updated_at=created_ts,
            )
        )
        orders_added += 1

    db.flush()
    reconcile_missing_order_items(db, rng)
    return orders_added


def _provision_initial_tickets(
    db: Session,
    customers: list[User],
    support_user: User,
    rng: random.Random,
) -> int:
    tickets_added = 0
    scenario_subjects = tuple(scenario[0] for scenario in SUPPORT_TICKET_SCENARIOS)

    for customer in customers:
        existing_ticket = (
            db.query(Ticket)
            .filter(
                Ticket.user_id == customer.id,
                Ticket.subject.in_(scenario_subjects),
            )
            .first()
        )
        if existing_ticket:
            continue

        scenarios = rng.sample(SUPPORT_TICKET_SCENARIOS, k=rng.randint(1, 3))
        for subject, description, customer_message, support_message in scenarios:
            ticket = Ticket(
                user_id=customer.id,
                subject=subject,
                description=description,
                status=rng.choice(TICKET_STATUSES),
            )
            db.add(ticket)
            db.flush()
            ticket.ticket_number = f"TKT-{ticket.id:03d}"
            db.add_all(
                [
                    TicketMessage(
                        ticket_id=ticket.id,
                        user_id=customer.id,
                        message=customer_message,
                    ),
                    TicketMessage(
                        ticket_id=ticket.id,
                        user_id=support_user.id,
                        message=support_message,
                    ),
                ]
            )
            tickets_added += 1

    db.flush()
    return tickets_added


def provision_cloud_database(target_engine: Engine = engine) -> dict[str, int]:
    """Idempotently ensure schema, baseline dataset, non-zero order totals, and sequences."""
    ensure_schema_columns(target_engine)

    with Session(target_engine) as db:
        if db.query(User).count() == 0:
            customer_password = (
                settings.DEMO_CUSTOMER_PASSWORD.get_secret_value()
            )
            support_password = settings.DEMO_SUPPORT_PASSWORD.get_secret_value()
            if (
                not customer_password.strip()
                or not support_password.strip()
            ):
                raise RuntimeError(
                    "DEMO_CUSTOMER_PASSWORD and DEMO_SUPPORT_PASSWORD must be set "
                    "to create the initial demo users."
                )
            if customer_password == support_password:
                raise RuntimeError(
                    "DEMO_CUSTOMER_PASSWORD and DEMO_SUPPORT_PASSWORD must differ."
                )

            customer_password_hash = hash_password(customer_password)
            support_password_hash = hash_password(support_password)
            for idx in range(1, 11):
                db.add(
                    User(
                        username=f"customer{idx}",
                        full_name=f"Demo Customer {idx}",
                        email=f"customer{idx}@example.com",
                        password_hash=customer_password_hash,
                        role="customer",
                        is_active=True,
                    )
                )
            db.add(
                User(
                    username="support1",
                    full_name="OfficeGear Support Executive",
                    email="support1@officegear.example.com",
                    password_hash=support_password_hash,
                    role="support",
                    is_active=True,
                )
            )
            db.commit()

        if db.query(Product).count() == 0:
            for item in INITIAL_CATALOG_PRODUCTS:
                db.add(Product(**item))
            db.commit()

        ProductService.ensure_catalog_defaults(db)

        rng = random.Random(42)
        if db.query(Order).count() == 0:
            customers = (
                db.query(User)
                .filter(User.role == "customer")
                .order_by(User.id.asc())
                .all()
            )
            support_user = db.query(User).filter(User.role == "support").first()
            if customers and support_user:
                _provision_initial_orders(db, customers, rng)
                _provision_initial_tickets(db, customers, support_user, rng)
                db.commit()

        reconcile_missing_order_items(db, rng)

        # Guarantee zero-total orders are recalculated even for custom/legacy idempotency keys
        remaining_zero = (
            db.query(Order)
            .filter(
                or_(Order.total_amount.is_(None), Order.total_amount <= Decimal("0.00"))
            )
            .all()
        )
        if remaining_zero:
            products = (
                db.query(Product)
                .filter(Product.price.isnot(None))
                .order_by(Product.id.asc())
                .all()
            )
            for order in remaining_zero:
                if products and not order.items:
                    det_rng = random.Random(1000 + int(order.id or 0))
                    picked = det_rng.sample(
                        products, k=min(len(products), det_rng.randint(1, 3))
                    )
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

        db.commit()

        summary = {
            "users": db.query(User).count(),
            "products": db.query(Product).count(),
            "orders": db.query(Order).count(),
            "tickets": db.query(Ticket).count(),
        }

    sync_postgres_sequences(target_engine)
    return summary


if __name__ == "__main__":
    counts = provision_cloud_database(engine)
    print(
        "Neon/PostgreSQL database provisioned and verified successfully: "
        f"users={counts['users']}, products={counts['products']}, "
        f"orders={counts['orders']}, tickets={counts['tickets']}"
    )
