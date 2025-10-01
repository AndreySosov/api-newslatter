import random

import pytest
from sqlalchemy import select

from src.application.dto.regular_letter import CreateLetterDTO
from src.application.interactors.create_regular_letter_interactor import CreateRegularLetterInteractor
from src.infrastructure.exceptions import CronFormatError
from src.infrastructure.postgres.tables import letters


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "time_interval",
    ("3w", "4d", "12h", "1y")
)
async def test_create_regular_letter_interactor(
        logger, transaction_manager, letters_mapper, session, redis_source, time_interval
):
    dto = CreateLetterDTO(
        client_id=random.randint(1, 100),
        email="email",
        liable_manager_name="liable_manager_name",
        liable_manager_email="liable_manager_email",
        time_interval=time_interval,
        enabled=1,
    )

    interactor = CreateRegularLetterInteractor(
        logger=logger,
        transaction_manager=transaction_manager,
        letters_mapper=letters_mapper,
        redis_source=redis_source
    )
    if time_interval == "1y":
        with pytest.raises(CronFormatError):
            await interactor(dto)
        return

    created = await interactor(dto)

    rows = await session.execute(select(letters))
    result = rows.mappings().all()
    assert len(result) == 1
    assert result[0].email == dto.email
    assert result[0].time_interval == dto.time_interval
    assert result[0].task_id == created.task_id
    logger.info(result[0].task_id.split())

