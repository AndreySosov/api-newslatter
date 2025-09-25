import pytest
from sqlalchemy import select

from src.infrastructure.exceptions import ObjDoesNotExistsError
from src.infrastructure.postgres.tables import letters


@pytest.mark.asyncio
async def test_letters_reader_get_all_letters(reader, session, insert_several_letters, logger):
    result = await reader.get_all_letters()

    rows = await session.execute(select(letters))
    expected = [
        {
            "id": row.id,
            "email": row.email,
            "liable_manager_email": row.liable_manager_email,
            "liable_manager_name": row.liable_manager_name,
            "time_interval": row.time_interval,
            "task_id": row.task_id
        }
        for row in rows.mappings().all()
    ]

    assert result == expected


@pytest.mark.asyncio
async def test_letters_reader_get_letter_by_email(reader, insert_several_letters, session, logger):
    rows = await session.execute(select(letters))
    first_one = rows.mappings().first()

    get_by_email = await reader.get_letter_by_email(email=first_one.email)

    assert get_by_email is not None
    assert get_by_email["id"] == first_one.id
    assert get_by_email["time_interval"] == first_one.time_interval
    assert get_by_email["liable_manager_name"] == first_one.liable_manager_name
    assert get_by_email["liable_manager_email"] == first_one.liable_manager_email
    assert get_by_email["task_id"] == first_one.task_id


@pytest.mark.asyncio
async def test_letters_reader_get_letter_by_email_non_existing_email(reader, session, logger):
    with pytest.raises(ObjDoesNotExistsError):
        await reader.get_letter_by_email(email="bla bla bla")
