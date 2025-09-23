from contextlib import asynccontextmanager

import pytest

from src.infrastructure.postgres.transaction_manager import TransactionManager


@pytest.mark.asyncio
async def test_transaction_manager(session):
    transaction_manager = TransactionManager(session)
    async with transaction_manager.transaction_context():
        assert True


@pytest.mark.asyncio
async def test_transaction_manager_raise_exception(session, monkeypatch):
    @asynccontextmanager
    async def failing_cm():
        raise Exception("Error")
        yield

    monkeypatch.setattr(session, "begin", failing_cm)
    transaction_manager = TransactionManager(session)
    with pytest.raises(Exception):
        async with transaction_manager.transaction_context():
            pass
