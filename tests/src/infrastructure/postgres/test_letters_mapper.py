import random
from src.infrastructure.exceptions import ObjDoesNotExistsError
import pytest
from sqlalchemy import select

from src.domain.entities.regular_letter import RegularLetter
from src.infrastructure.postgres.tables import letters


@pytest.fixture(name="letter")
def regular_letter_entity() -> RegularLetter:
    return RegularLetter(
        client_id=random.randint(1, 100),
        email="email",
        liable_manager_name="liable_manager_name",
        liable_manager_email="liable_manager_email",
        time_interval="time_interval",
        task_id="task_id",
        enabled=1,
    )


@pytest.mark.asyncio
async def test_create_and_get_letter(letter, letters_mapper, session):
    await letters_mapper.create(data=letter)

    rows = await session.execute(select(letters))
    result = rows.mappings().all()

    assert len(result) == 1
    assert result[0].email == letter.email
    assert result[0].liable_manager_name == letter.liable_manager_name
    assert result[0].liable_manager_email == letter.liable_manager_email
    assert result[0].time_interval == letter.time_interval
    assert result[0].task_id == letter.task_id
    assert result[0].enabled == 1



@pytest.mark.asyncio
async def test_create_with_null_fields(letters_mapper):
    letter = RegularLetter(
        client_id=random.randint(1, 100),
        email="email",
        liable_manager_name=None,
        liable_manager_email=None,
        time_interval="time_interval",
        task_id="task_id",
        enabled=1,
    )
    await letters_mapper.create(data=letter)


@pytest.mark.asyncio
async def test_update_if_exists_during_create(letter, letters_mapper):
    await letters_mapper.create(data=letter)
    new_letter = RegularLetter(
        client_id=letter.client_id,
        email="new email",
        liable_manager_name="new liable_manager_name",
        liable_manager_email="new liable_manager_email",
        time_interval="new time_interval",
        task_id="new task_id",
        enabled=1,
    )
    await letters_mapper.create(data=new_letter)
    received = await letters_mapper.get_by_client_id(client_id=letter.client_id)
    assert received.email == new_letter.email
    assert received.liable_manager_name == new_letter.liable_manager_name
    assert received.liable_manager_email == new_letter.liable_manager_email
    assert received.time_interval == new_letter.time_interval
    assert received.task_id == new_letter.task_id
    assert received.enabled == new_letter.enabled


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "exists",
    (True, False)
)
async def test_get_by_client_id(letter, letters_mapper, exists):
    if not exists:
        with pytest.raises(ObjDoesNotExistsError):
            await letters_mapper.get_by_client_id(client_id=random.randint(1, 100))
        return

    await letters_mapper.create(data=letter)

    received = await letters_mapper.get_by_client_id(client_id=letter.client_id)
    assert received is not None

    assert received.email == letter.email
    assert received.liable_manager_name == letter.liable_manager_name
    assert received.liable_manager_email == letter.liable_manager_email
    assert received.time_interval == letter.time_interval
    assert received.task_id == letter.task_id
    assert received.enabled == letter.enabled


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "exists",
    (True, False)
)
async def test_disable_regular_letter(letter, letters_mapper, exists, session):
    if not exists:
        with pytest.raises(ObjDoesNotExistsError):
            await letters_mapper.disable_regular_letter(client_id=random.randint(1, 100))
        return

    await letters_mapper.create(data=letter)

    await letters_mapper.disable_regular_letter(client_id=letter.client_id)

    rows = await session.execute(select(letters).where(letters.c.client_id == letter.client_id))
    received = rows.mappings().first()

    assert received.email == letter.email
    assert received.liable_manager_name == letter.liable_manager_name
    assert received.liable_manager_email == letter.liable_manager_email
    assert received.time_interval == letter.time_interval
    assert received.task_id == letter.task_id
    assert received.enabled == (not letter.enabled)
