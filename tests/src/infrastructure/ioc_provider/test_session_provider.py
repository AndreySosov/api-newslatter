from dishka import make_async_container
import pytest

from src.infrastructure.ioc_container import SessionProvider
from src.infrastructure.config.config_storage import Config
from sqlalchemy.ext.asyncio import (
    AsyncSession)

from src.infrastructure.postgres.letter_mapper import LettersMapper
from src.infrastructure.postgres.transaction_manager import TransactionManager
from src.infrastructure.reader.letters_reader import LettersReader


@pytest.mark.asyncio
async def test_session_provider(config):
    container = make_async_container(
        SessionProvider(),
        context={Config: config}
    )
    async with container() as request_scope:
        assert await request_scope.get(AsyncSession)

        assert await request_scope.get(TransactionManager)

        assert await request_scope.get(LettersMapper)
        assert await request_scope.get(LettersReader)
