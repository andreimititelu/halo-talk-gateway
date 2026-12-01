import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine, text

TEST_DATABASE_VARIABLE = "HALOTALK_TEST_DATABASE_URL"
GATEWAY_SCHEMAS = {"audit", "content"}

pytestmark = pytest.mark.db


@pytest.fixture
def database_url(monkeypatch: pytest.MonkeyPatch) -> str:
    url = os.environ.get(TEST_DATABASE_VARIABLE)
    if not url:
        pytest.skip(f"{TEST_DATABASE_VARIABLE} is not set")
    monkeypatch.delenv("HALOTALK_CONFIG", raising=False)
    monkeypatch.setenv("HALOTALK_DATABASE__URL", url)
    return url


@pytest.fixture
def engine(database_url: str) -> Iterator[Engine]:
    engine = create_engine(database_url)
    yield engine
    engine.dispose()


@pytest.fixture
def alembic_config() -> Config:
    return Config(Path(__file__).parent.parent / "alembic.ini")


def existing_schemas(engine: Engine) -> set[str]:
    with engine.connect() as connection:
        rows = connection.execute(text("SELECT schema_name FROM information_schema.schemata"))
        return {row[0] for row in rows} & GATEWAY_SCHEMAS


def applied_revisions(engine: Engine) -> list[str]:
    with engine.connect() as connection:
        rows = connection.execute(text("SELECT version_num FROM alembic_version"))
        return [row[0] for row in rows]


def test_migrations_apply_and_roll_back(engine: Engine, alembic_config: Config) -> None:
    command.downgrade(alembic_config, "base")
    assert existing_schemas(engine) == set()

    command.upgrade(alembic_config, "head")
    assert existing_schemas(engine) == GATEWAY_SCHEMAS
    assert applied_revisions(engine) == ["0001"]

    command.downgrade(alembic_config, "base")
    assert existing_schemas(engine) == set()
    assert applied_revisions(engine) == []

    # A second round shows the rollback left nothing behind that blocks applying again.
    command.upgrade(alembic_config, "head")
    assert existing_schemas(engine) == GATEWAY_SCHEMAS
    command.downgrade(alembic_config, "base")
