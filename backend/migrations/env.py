from logging.config import fileConfig

from alembic import context

from app.core.config import settings
from app.database.db import Base, create_database_engine, engine
from app.models.cart_item import CartItem  # noqa: F401
from app.models.order import Order, OrderItem  # noqa: F401
from app.models.order_status_history import OrderStatusHistory  # noqa: F401
from app.models.product import Product  # noqa: F401
from app.models.ticket import Ticket  # noqa: F401
from app.models.ticket_message import TicketMessage  # noqa: F401
from app.models.ticket_status_history import TicketStatusHistory  # noqa: F401
from app.models.user import User  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _get_migration_engine():
    unpooled = (settings.DATABASE_URL_UNPOOLED or "").strip()
    if unpooled:
        return create_database_engine(unpooled), True
    return engine, False


def run_migrations_offline() -> None:
    migration_engine, should_dispose = _get_migration_engine()
    try:
        context.configure(
            url=migration_engine.url,
            target_metadata=target_metadata,
            literal_binds=True,
            dialect_opts={"paramstyle": "named"},
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()
    finally:
        if should_dispose:
            migration_engine.dispose()


def run_migrations_online() -> None:
    migration_engine, should_dispose = _get_migration_engine()
    try:
        with migration_engine.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
                render_as_batch=connection.dialect.name == "sqlite",
            )

            with context.begin_transaction():
                context.run_migrations()
    finally:
        if should_dispose:
            migration_engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
