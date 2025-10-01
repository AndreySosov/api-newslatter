import random

import pytest
from sqlalchemy import insert, select

from src.application.interactors.remove_from_scheduling_interactor import RemoveFromSchedulingInteractor
from src.infrastructure.postgres.tables import letters
from src.presentation.taskiq_api.tasks import execute_regular_task


@pytest.mark.asyncio
async def test_remove_from_scheduling_interactor(
        redis_source, letters_mapper, session, logger,
        transaction_manager
):
    task = await execute_regular_task.schedule_by_cron(
        source=redis_source, cron="* * * * *",
    )
    email = "fake email"
    client_id = random.randint(1, 100)
    await session.execute(
        insert(letters).values(
            client_id=client_id,
            email=email,
            liable_manager_name="liable_manager_name",
            liable_manager_email="liable_manager_email",
            time_interval="time",
            task_id=task.schedule_id,
            enabled=1,
        )
    )
    await session.commit()

    interactor = RemoveFromSchedulingInteractor(
        transaction_manager=transaction_manager,
        logger=logger,
        redis_source=redis_source,
        letters_mapper=letters_mapper,
    )

    await interactor(client_id=client_id)

    rows = await session.execute(select(letters).where(letters.c.email == email))
    result = rows.mappings().first()
    assert result is not None
    assert result.enabled is 0
