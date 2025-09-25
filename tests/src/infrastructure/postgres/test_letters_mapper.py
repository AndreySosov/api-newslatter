import pytest
from sqlalchemy import select

from src.domain.entities.regular_letter import RegularLetter
from src.infrastructure.postgres.tables import letters


@pytest.mark.asyncio
async def test_create_and_get_letter(letters_mapper, session):
    letter = RegularLetter(
        email="email",
        liable_manager_name="liable_manager_name",
        liable_manager_email="liable_manager_email",
        time_interval="time_interval",
        task_id="task_id"
    )
    await letters_mapper.create(data=letter)

    rows = await session.execute(select(letters))
    result = rows.mappings().all()

    assert len(result) == 1
    assert result[0].email == "email"
    assert result[0].liable_manager_name == "liable_manager_name"
    assert result[0].liable_manager_email == "liable_manager_email"
    assert result[0].time_interval == "time_interval"
    assert result[0].task_id == "task_id"
