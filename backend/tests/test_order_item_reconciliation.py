import random
from decimal import Decimal

import pytest
from pydantic import SecretStr
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.database.bootstrap_dataset import (
    provision_cloud_database,
    reconcile_missing_order_items,
)
from app.database.db import Base
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.ticket import Ticket
from app.models.user import User


@pytest.fixture
def isolated_database():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        yield db
    engine.dispose()


def test_reconciles_missing_imported_orders_and_recalculates_totals(isolated_database):
    customer = User(
        username="customer",
        password_hash="hash",
        role="customer",
    )
    isolated_database.add(customer)
    isolated_database.flush()
    isolated_database.add_all(
        [
            Product(
                id=1,
                name="Keyboard",
                description="Mechanical keyboard",
                category="Accessories",
                stock=10,
                price=Decimal("25.00"),
            ),
            Product(
                id=2,
                name="Mouse",
                description="Wireless mouse",
                category="Accessories",
                stock=12,
                price=Decimal("10.00"),
            ),
        ]
    )
    imported_order = Order(
        order_number="ORD-001",
        customer_id=customer.id,
        customer_name=customer.username,
        status="PROCESSING",
        total_amount=Decimal("0.00"),
        idempotency_key="initial-order-001",
    )
    regular_order = Order(
        order_number="ORD-REAL",
        customer_id=customer.id,
        customer_name=customer.username,
        status="PROCESSING",
        total_amount=Decimal("50.00"),
        idempotency_key="checkout-key",
    )
    isolated_database.add_all([imported_order, regular_order])
    isolated_database.commit()

    updated_count = reconcile_missing_order_items(
        isolated_database, random.Random(7)
    )
    isolated_database.commit()

    assert updated_count == 1
    assert imported_order.items
    assert all(item.product_id in {1, 2} for item in imported_order.items)
    assert imported_order.total_amount > Decimal("0.00")
    assert imported_order.total_amount == sum(
        (
            Decimal(str(item.unit_price)) * item.quantity
            for item in imported_order.items
        ),
        Decimal("0.00"),
    )
    assert regular_order.items == []
    assert regular_order.total_amount == Decimal("50.00")

    assert reconcile_missing_order_items(isolated_database, random.Random(7)) == 0
    assert isolated_database.query(OrderItem).count() == len(imported_order.items)


def test_reconcile_requires_product_catalog(isolated_database):
    customer = User(
        username="customer",
        password_hash="hash",
        role="customer",
    )
    isolated_database.add(customer)
    isolated_database.flush()
    isolated_database.add(
        Order(
            order_number="ORD-001",
            customer_id=customer.id,
            customer_name=customer.username,
            status="PROCESSING",
            total_amount=Decimal("0.00"),
            idempotency_key="initial-order-001",
        )
    )
    isolated_database.commit()

    with pytest.raises(RuntimeError, match="product catalog is empty"):
        reconcile_missing_order_items(isolated_database, random.Random(7))


def test_provision_cloud_database_creates_complete_nonzero_dataset(
    tmp_path, monkeypatch
):
    customer_password = "test-customer-bootstrap-password"
    support_password = "test-support-bootstrap-password"
    monkeypatch.setattr(
        "app.core.config.settings.DEMO_CUSTOMER_PASSWORD",
        SecretStr(customer_password),
    )
    monkeypatch.setattr(
        "app.core.config.settings.DEMO_SUPPORT_PASSWORD",
        SecretStr(support_password),
    )
    db_file = tmp_path / "provision_test.db"
    test_engine = create_engine(f"sqlite:///{db_file}")
    try:
        summary = provision_cloud_database(test_engine)
        assert summary["users"] == 11
        assert summary["products"] == 15
        assert summary["orders"] == 30
        assert summary["tickets"] >= 10

        with Session(test_engine) as db:
            zero_orders = (
                db.query(Order)
                .filter(Order.total_amount <= Decimal("0.00"))
                .count()
            )
            assert zero_orders == 0
            assert db.query(Ticket).count() == summary["tickets"]

            customer = db.query(User).filter_by(username="customer1").one()
            support = db.query(User).filter_by(username="support1").one()
            assert verify_password(customer_password, customer.password_hash)
            assert verify_password(support_password, support.password_hash)
            assert not verify_password(customer_password, support.password_hash)
    finally:
        test_engine.dispose()


def test_provision_cloud_database_requires_demo_passwords_for_new_users(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        "app.core.config.settings.DEMO_CUSTOMER_PASSWORD", SecretStr("")
    )
    monkeypatch.setattr(
        "app.core.config.settings.DEMO_SUPPORT_PASSWORD", SecretStr("")
    )
    test_engine = create_engine(f"sqlite:///{tmp_path / 'missing_passwords.db'}")
    try:
        with pytest.raises(RuntimeError, match="DEMO_CUSTOMER_PASSWORD"):
            provision_cloud_database(test_engine)

        with Session(test_engine) as db:
            assert db.query(User).count() == 0
    finally:
        test_engine.dispose()


def test_provision_cloud_database_requires_distinct_demo_passwords(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        "app.core.config.settings.DEMO_CUSTOMER_PASSWORD",
        SecretStr("test-shared-bootstrap-password"),
    )
    monkeypatch.setattr(
        "app.core.config.settings.DEMO_SUPPORT_PASSWORD",
        SecretStr("test-shared-bootstrap-password"),
    )
    test_engine = create_engine(f"sqlite:///{tmp_path / 'shared_passwords.db'}")
    try:
        with pytest.raises(RuntimeError, match="must differ"):
            provision_cloud_database(test_engine)

        with Session(test_engine) as db:
            assert db.query(User).count() == 0
    finally:
        test_engine.dispose()
