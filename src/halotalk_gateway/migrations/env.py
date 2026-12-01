"""Alembic environment: takes the database address from the gateway configuration."""

from alembic import context
from sqlalchemy import create_engine

from halotalk_gateway.config import ConfigError, load_settings


def run_migrations() -> None:
    settings = load_settings()
    if settings.database is None:
        raise ConfigError(
            "No database configured: set database.url in the configuration file "
            "or HALOTALK_DATABASE__URL in the environment"
        )
    engine = create_engine(settings.database.url.get_secret_value())
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=None)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    raise ConfigError("Generating SQL without a database connection is not supported")

run_migrations()
