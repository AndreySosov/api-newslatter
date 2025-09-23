import pytest
from src.infrastructure.reader.letters_reader import LettersReader
from src.infrastructure.postgres.tables import letters
from sqlalchemy import select


@pytest.mark.asyncio
async def test_letters_reader(insert_several_letters, session, logger):
    reader = LettersReader(session)
    result = await reader.get_all_letters()

    rows = await session.execute(select(letters))
    expected = [
        {
            "id": row.id,
            "email": row.email,
            "time_interval": row.time_interval,
            "task_id": row.task_id
        }
        for row in rows.mappings().all()
    ]

    assert result == expected
