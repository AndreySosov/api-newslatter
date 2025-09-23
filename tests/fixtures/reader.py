import pytest_asyncio

from src.infrastructure.reader.letters_reader import LettersReader


@pytest_asyncio.fixture(name="reader")
async def letters_reader(session):
    return LettersReader(session)
