from contextlib import asynccontextmanager

import pytest

from src.infrastructure.exceptions import TransactionError
from src.infrastructure.postgres.transaction_manager import TransactionManager


@pytest.mark.asyncio
async def test_transaction_manager(session, logger):
    transaction_manager = TransactionManager(session, logger)
    async with transaction_manager.transaction_context():
        assert True


@pytest.mark.asyncio
async def test_transaction_manager_raise_exception(session, monkeypatch, logger):
    @asynccontextmanager
    async def failing_cm():
        raise TransactionError("Error")
        yield

    monkeypatch.setattr(session, "begin", failing_cm)
    transaction_manager = TransactionManager(session, logger)
    with pytest.raises(Exception):
        async with transaction_manager.transaction_context():
            pass
