import pytest_asyncio
from src.infrastructure.postgres.letter_mapper import LettersMapper


@pytest_asyncio.fixture
async def letter_mapper(session):
    return LettersMapper(session)
