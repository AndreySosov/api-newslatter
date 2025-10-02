import random

import pytest_asyncio
from faker import Faker
from sqlalchemy import insert
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.infrastructure.postgres.tables import letters, metadata
from src.infrastructure.postgres.transaction_manager import TransactionManager
import re


@pytest_asyncio.fixture(scope="session")
async def engine(where_is_running, config):
    if where_is_running == "docker":
        db_dsn = "postgresql+asyncpg://user:password@test-postgres:5432/newsletter_backend_test"
    elif where_is_running == "ci_cd":
        db_dsn = re.sub(r"/([^/]+)$", "/tests", config.db_dsn)
    else:
        db_dsn = "postgresql+asyncpg://user:password@localhost:5432/newsletter_backend_test"

    engine = create_async_engine(db_dsn, echo=False, pool_pre_ping=True)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(scope="session")
async def session_maker(engine):
    return async_sessionmaker(bind=engine, expire_on_commit=False)


@pytest_asyncio.fixture(scope="function")
async def session(session_maker):
    session = session_maker()
    yield session
    await session.close()


@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_db(engine, logger):
    async with engine.begin() as conn:
        await conn.run_sync(metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def transaction_manager(session, logger):
    return TransactionManager(session, logger)


fake = Faker()


@pytest_asyncio.fixture(scope="function")
async def insert_several_letters(session):
    fake_letters_amount = random.randint(1, 5)

    for _ in range(fake_letters_amount):
        await session.execute(
            insert(letters).values(
                client_id=random.randint(1, 1000),
                email=fake.email(),
                liable_manager_name=fake.name(),
                liable_manager_email=fake.email(),
                time_interval=fake.word(),
                task_id=str(fake.uuid4()),
                enabled=1
            )
        )
    await session.commit()
    return fake_letters_amount
